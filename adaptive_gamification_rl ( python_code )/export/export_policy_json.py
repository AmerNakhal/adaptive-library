import json
from pathlib import Path
from typing import Dict, List, Any, Optional

import numpy as np
import torch

from export.action_mapper import map_action_to_decision


DEFAULT_STATE_NAMES = ["eng", "mot", "flow", "perf"]


def sample_states(resolution: float = 0.25) -> List[List[float]]:
    """
    Generate a regular discretized state grid over:
        [engagement, motivation, flow, performance]

    Example with resolution=0.25:
        0.00, 0.25, 0.50, 0.75, 1.00
    """
    if resolution <= 0 or resolution > 1:
        raise ValueError("resolution must be in the range (0, 1].")

    values = np.arange(0.0, 1.0 + resolution, resolution, dtype=np.float32)
    values = np.clip(values, 0.0, 1.0)

    states = []
    for eng in values:
        for mot in values:
            for flow in values:
                for perf in values:
                    states.append([
                        float(round(eng.item(), 6)),
                        float(round(mot.item(), 6)),
                        float(round(flow.item(), 6)),
                        float(round(perf.item(), 6)),
                    ])
    return states


def format_state_value(value: float, decimals: int = 2) -> str:
    """
    Format a floating-point state value into a stable string form.
    """
    return f"{float(value):.{decimals}f}"


def encode_state_key(state: List[float], decimals: int = 2) -> str:
    """
    Convert a state vector [eng, mot, flow, perf] into a deterministic key.

    Example:
        [0.5, 0.25, 0.75, 1.0]
    ->  "eng=0.50|mot=0.25|flow=0.75|perf=1.00"
    """
    if len(state) != 4:
        raise ValueError("State must contain exactly 4 values: [eng, mot, flow, perf].")

    return (
        f"eng={format_state_value(state[0], decimals)}|"
        f"mot={format_state_value(state[1], decimals)}|"
        f"flow={format_state_value(state[2], decimals)}|"
        f"perf={format_state_value(state[3], decimals)}"
    )


def state_to_dict(state: List[float]) -> Dict[str, float]:
    """
    Convert [eng, mot, flow, perf] to a named dictionary.
    """
    if len(state) != 4:
        raise ValueError("State must contain exactly 4 values: [eng, mot, flow, perf].")

    return {
        "eng": float(state[0]),
        "mot": float(state[1]),
        "flow": float(state[2]),
        "perf": float(state[3]),
    }


def _to_state_tensor(state: List[float], device: Optional[torch.device] = None) -> torch.Tensor:
    tensor = torch.tensor(state, dtype=torch.float32)
    if device is not None:
        tensor = tensor.to(device)
    return tensor


def select_action_for_export(agent, state: List[float], device: Optional[torch.device] = None) -> Dict[str, Any]:
    """
    Deterministic action selection for export.

    This MUST use deterministic policy extraction, not stochastic sampling.
    """
    state_tensor = _to_state_tensor(state, device=device)

    details = agent.select_action_deterministic(state_tensor, return_details=True)

    return {
        "action": int(details["action"]),
        "action_label": str(details["action_label"]),
        "probs": [float(p) for p in details["probs"]],
        "value": float(details["value"]),
        "entropy": float(details["entropy"]),
        "log_prob": float(details["log_prob"]),
    }


def build_exported_policy(
    agent,
    resolution: float = 0.25,
    decimals: int = 2,
    device: Optional[torch.device] = None,
) -> Dict[str, Any]:
    """
    Build the full exported policy artifact.

    Output structure:
    {
      "metadata": {...},
      "policy": {
          "<encoded_state_key>": {
              "state_key": str,
              "state": {...},
              "action": int,
              "action_label": str,
              "decision": {...},
              "probs": [...],
              "value": float
          },
          ...
      }
    }
    """
    agent.eval()

    states = sample_states(resolution=resolution)
    policy_dict = {}

    for state in states:
        key = encode_state_key(state, decimals=decimals)
        action_details = select_action_for_export(agent, state, device=device)
        decision = map_action_to_decision(action_details["action"], state)

        policy_dict[key] = {
            "state_key": key,
            "state": state_to_dict(state),
            "action": int(action_details["action"]),
            "action_label": str(action_details["action_label"]),
            "decision": decision,
            "probs": action_details["probs"],
            "value": float(action_details["value"]),
        }

    if len(policy_dict) != len(states):
        raise RuntimeError("Exported policy table size does not match sampled state grid size.")

    export_obj = {
        "metadata": {
            "format_version": "2.1",
            "policy_type": "deterministic_lookup_table",
            "export_mode": "deterministic_policy_lookup_export",
            "state_order": DEFAULT_STATE_NAMES,
            "state_key_format": "eng=<v>|mot=<v>|flow=<v>|perf=<v>",
            "state_decimals": int(decimals),
            "export_resolution": float(resolution),
            "state_dim": 4,
            "num_exported_states": len(states),
            "num_actions": int(getattr(agent, "num_actions", 6)),
            "action_names": getattr(agent, "ACTION_LABELS", None),
            "action_selection": "deterministic_argmax",
            "decision_mapping": "action_mapper_v1",
            "notes": (
                "Policy exported from trained PPO agent using deterministic argmax "
                "selection over discretized deployment-aligned state space."
            ),
        },
        "policy": policy_dict,
    }

    return export_obj


def export_policy_to_json(
    agent,
    path: str,
    resolution: float = 0.25,
    decimals: int = 2,
    device: Optional[torch.device] = None,
):
    """
    Export the trained policy into a deterministic JSON lookup artifact.
    """
    print("📤 Exporting deterministic adaptive policy...")

    export_obj = build_exported_policy(
        agent=agent,
        resolution=resolution,
        decimals=decimals,
        device=device,
    )

    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export_obj, f, indent=2, ensure_ascii=False)

    summary = export_policy_summary(export_obj)
    summary_path = output_path.with_suffix(".summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"✅ Adaptive policy exported to {output_path}")
    print(f"✅ Policy summary exported to {summary_path}")
    print(f"   - Exported states: {export_obj['metadata']['num_exported_states']}")
    print(f"   - Resolution: {export_obj['metadata']['export_resolution']}")
    print(f"   - Selection mode: {export_obj['metadata']['action_selection']}")

    return export_obj


def load_policy_dict(path: str) -> Dict[str, Any]:
    """
    Load exported policy JSON.

    Returns the full exported object:
        {
          "metadata": {...},
          "policy": {...}
        }

    If you only need the actual policy table, use:
        load_policy_table(path)
    """
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_policy_table(path: str) -> Dict[str, Any]:
    """
    Load only the 'policy' table from an exported JSON artifact.
    """
    exported = load_policy_dict(path)

    if "policy" not in exported:
        raise ValueError("Invalid exported policy file: missing 'policy' field.")

    return exported["policy"]


def lookup_exported_decision(
    policy_table: Dict[str, Any],
    state: List[float],
    decimals: int = 2,
) -> Optional[Dict[str, Any]]:
    """
    Look up a state in the exported policy table.

    Returns the full entry or None if not found.
    """
    key = encode_state_key(state, decimals=decimals)
    return policy_table.get(key)


def export_policy_summary(exported_obj: Dict[str, Any]) -> Dict[str, Any]:
    """
    Small helper summary for debugging / logging.
    """
    metadata = exported_obj.get("metadata", {})
    policy = exported_obj.get("policy", {})

    return {
        "format_version": metadata.get("format_version"),
        "policy_type": metadata.get("policy_type"),
        "export_mode": metadata.get("export_mode"),
        "state_dim": metadata.get("state_dim"),
        "num_exported_states": metadata.get("num_exported_states", len(policy)),
        "export_resolution": metadata.get("export_resolution"),
        "action_selection": metadata.get("action_selection"),
        "num_actions": metadata.get("num_actions"),
    }