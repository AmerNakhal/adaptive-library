import json
from pathlib import Path
from typing import Optional, Dict, Any

import torch


def _build_default_metadata(agent, export_torchscript: bool) -> Dict[str, Any]:
    metadata = {
        "artifact_type": "ppo_agent_export",
        "num_states": getattr(agent, "num_states", None),
        "num_actions": getattr(agent, "num_actions", None),
        "hidden_sizes": list(getattr(agent, "hidden_sizes", []))
        if getattr(agent, "hidden_sizes", None) is not None
        else None,
        "activation": getattr(agent, "activation_name", None),
        "learning_rate": getattr(agent, "learning_rate", None),
        "torchscript_requested": bool(export_torchscript),
    }
    return metadata


def export_model(
    agent,
    path: str = "checkpoints/ppo_agent.pt",
    export_torchscript: bool = True,
    example_state: Optional[torch.Tensor] = None,
    metadata: Optional[Dict[str, Any]] = None,
):
    """
    Export trained model artifacts.

    Exports:
    1) Standard PyTorch checkpoint via agent.save(...)
    2) Optional TorchScript artifact for portable serialization
    3) JSON metadata sidecar
    4) Export summary JSON

    Args:
        agent:
            Trained PPOAgent instance.
        path:
            Base path for the checkpoint file.
        export_torchscript:
            Whether to also export a TorchScript version.
        example_state:
            Optional example input tensor for tracing fallback.
            If not provided, a zero tensor with shape [1, agent.num_states] is used.
        metadata:
            Optional dictionary to merge with default export metadata.

    Returns:
        dict with exported artifact paths and export status details.
    """
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    exported_paths = {}

    # ---------------------------------------------------------
    # Prepare model state
    # ---------------------------------------------------------
    agent.eval()

    # ---------------------------------------------------------
    # 1) Save standard PyTorch checkpoint
    # ---------------------------------------------------------
    agent.save(str(output_path))
    exported_paths["checkpoint"] = str(output_path)
    print(f"✅ Checkpoint exported to {output_path}")

    # ---------------------------------------------------------
    # 2) Save metadata sidecar
    # ---------------------------------------------------------
    default_metadata = _build_default_metadata(agent, export_torchscript=export_torchscript)
    if metadata is not None:
        default_metadata.update(metadata)

    metadata_path = output_path.with_suffix(".metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(default_metadata, f, indent=2, ensure_ascii=False)
    exported_paths["metadata"] = str(metadata_path)
    print(f"✅ Metadata exported to {metadata_path}")

    # ---------------------------------------------------------
    # 3) Save optional TorchScript artifact
    # ---------------------------------------------------------
    if export_torchscript:
        script_path = output_path.with_name(output_path.stem + "_scripted.pt")

        try:
            scripted = torch.jit.script(agent)
            torch.jit.save(scripted, str(script_path))
            exported_paths["torchscript"] = str(script_path)
            exported_paths["torchscript_mode"] = "script"
            print(f"✅ TorchScript model exported to {script_path}")

        except Exception as script_error:
            exported_paths["torchscript_script_error"] = str(script_error)
            print(f"⚠️ torch.jit.script failed: {script_error}")
            print("⚠️ Falling back to torch.jit.trace ...")

            if example_state is None:
                device = next(agent.parameters()).device
                example_state = torch.zeros((1, agent.num_states), dtype=torch.float32, device=device)

            exported_paths["trace_example_shape"] = list(example_state.shape)
            exported_paths["trace_example_device"] = str(example_state.device)

            try:
                traced = torch.jit.trace(agent, example_state)
                torch.jit.save(traced, str(script_path))
                exported_paths["torchscript"] = str(script_path)
                exported_paths["torchscript_mode"] = "trace"
                print(f"✅ Traced TorchScript model exported to {script_path}")

            except Exception as trace_error:
                exported_paths["torchscript_trace_error"] = str(trace_error)
                print(f"⚠️ TorchScript export failed completely: {trace_error}")

    # ---------------------------------------------------------
    # 4) Save export summary
    # ---------------------------------------------------------
    summary_path = output_path.with_name(output_path.stem + "_export_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(exported_paths, f, indent=2, ensure_ascii=False)
    exported_paths["export_summary"] = str(summary_path)
    print(f"✅ Export summary saved to {summary_path}")

    return exported_paths