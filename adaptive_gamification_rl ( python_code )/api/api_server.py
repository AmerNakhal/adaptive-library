import os
import time
from typing import Optional, Dict, Any, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from export.export_policy_json import (
    load_policy_dict,
    load_policy_table,
    encode_state_key,
)


DEFAULT_POLICY_PATH = os.getenv("ADAPTIVE_POLICY_PATH", "export/adaptive_policy.json")

app = FastAPI(title="Adaptive Gamification API", version="2.1")


class LearnerState(BaseModel):
    """
    Deployment-aligned learner state:
        eng  -> engagement
        mot  -> motivation
        flow -> flow
        perf -> performance
    """
    eng: float = Field(..., ge=0.0, le=1.0, description="Engagement")
    mot: float = Field(..., ge=0.0, le=1.0, description="Motivation")
    flow: float = Field(..., ge=0.0, le=1.0, description="Flow")
    perf: float = Field(..., ge=0.0, le=1.0, description="Performance")


class DecisionResponse(BaseModel):
    key: str
    found_exact_match: bool
    used_fallback: bool
    action: int
    decision: Dict[str, Any]
    state: Dict[str, float]
    probs: Optional[list] = None
    value: Optional[float] = None
    latency_ms: Optional[float] = None


class ActionResponse(BaseModel):
    action: int
    next_difficulty: Optional[Any] = None
    support_strategy: Optional[Any] = None
    found_exact_match: bool
    used_fallback: bool
    latency_ms: Optional[float] = None


class ValidationResponse(BaseModel):
    key: str
    repeats: int
    identical: bool
    found_exact_match: bool
    used_fallback_count: int
    action: int
    mean_latency_ms: float


class BatchDecisionItem(BaseModel):
    index: int
    key: Optional[str]
    found_exact_match: bool
    used_fallback: bool
    success: bool
    action: Optional[int] = None
    latency_ms: Optional[float] = None
    detail: Optional[str] = None


class BatchValidationResponse(BaseModel):
    count: int
    results: List[BatchDecisionItem]


def _load_exported_policy(path: str = DEFAULT_POLICY_PATH):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Policy file not found at: {path}")

    exported = load_policy_dict(path)
    policy_table = load_policy_table(path)

    metadata = exported.get("metadata", {})
    return exported, metadata, policy_table


def _state_to_list(state: LearnerState):
    return [state.eng, state.mot, state.flow, state.perf]


def _snap_to_grid(state_list, decimals=2, step=0.25):
    def snap(v):
        return round(round(v / step) * step, decimals)

    return [snap(v) for v in state_list]


def _find_nearest_key(policy_table, state_list, decimals=2, step=0.25):
    """
    Optional fallback:
    if exact lookup fails, snap values to nearest grid step by default.
    """
    snapped_state = _snap_to_grid(state_list, decimals=decimals, step=step)
    snapped_key = encode_state_key(snapped_state, decimals=decimals)

    if snapped_key in policy_table:
        return snapped_key, policy_table[snapped_key]

    return None, None


def _resolve_decision(state_list, policy_table, metadata):
    """
    Core lookup routine shared by multiple endpoints.
    Returns:
        key, entry, found_exact_match, used_fallback
    """
    decimals = int(metadata.get("state_decimals", 2))
    export_resolution = float(metadata.get("export_resolution", 0.25))

    key = encode_state_key(state_list, decimals=decimals)
    entry = policy_table.get(key)

    found_exact_match = True
    used_fallback = False

    if entry is None:
        found_exact_match = False
        used_fallback = True

        fallback_key, fallback_entry = _find_nearest_key(
            policy_table=policy_table,
            state_list=state_list,
            decimals=decimals,
            step=export_resolution,
        )

        if fallback_entry is None:
            return None, None, False, True

        key = fallback_key
        entry = fallback_entry

    return key, entry, found_exact_match, used_fallback


@app.on_event("startup")
def startup_event():
    global EXPORTED_POLICY, POLICY_METADATA, POLICY_TABLE
    EXPORTED_POLICY, POLICY_METADATA, POLICY_TABLE = _load_exported_policy(DEFAULT_POLICY_PATH)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "policy_loaded": POLICY_TABLE is not None,
        "policy_path": DEFAULT_POLICY_PATH,
        "num_states": POLICY_METADATA.get("num_states"),
        "policy_type": POLICY_METADATA.get("policy_type"),
        "format_version": POLICY_METADATA.get("format_version"),
        "state_decimals": POLICY_METADATA.get("state_decimals"),
        "export_resolution": POLICY_METADATA.get("export_resolution"),
        "num_entries": len(POLICY_TABLE) if POLICY_TABLE is not None else 0,
    }


@app.get("/metadata")
def metadata():
    return POLICY_METADATA


@app.post("/get_decision", response_model=DecisionResponse)
def get_decision(state: LearnerState):
    start = time.perf_counter()

    state_list = _state_to_list(state)
    key, entry, found_exact_match, used_fallback = _resolve_decision(
        state_list=state_list,
        policy_table=POLICY_TABLE,
        metadata=POLICY_METADATA,
    )

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="No matching policy entry found for the provided state.",
        )

    latency_ms = (time.perf_counter() - start) * 1000.0

    return {
        "key": key,
        "found_exact_match": found_exact_match,
        "used_fallback": used_fallback,
        "action": int(entry["action"]),
        "decision": entry["decision"],
        "state": entry["state"],
        "probs": entry.get("probs"),
        "value": entry.get("value"),
        "latency_ms": float(latency_ms),
    }


@app.post("/get_action", response_model=ActionResponse)
def get_action(state: LearnerState):
    """
    Backward-compatible lightweight endpoint.
    Returns only the action id and decision essentials,
    plus exact-match/fallback metadata and latency.
    """
    start = time.perf_counter()

    state_list = _state_to_list(state)
    key, entry, found_exact_match, used_fallback = _resolve_decision(
        state_list=state_list,
        policy_table=POLICY_TABLE,
        metadata=POLICY_METADATA,
    )

    if entry is None:
        raise HTTPException(
            status_code=404,
            detail="No matching action found for the provided state.",
        )

    latency_ms = (time.perf_counter() - start) * 1000.0

    return {
        "action": int(entry["action"]),
        "next_difficulty": entry["decision"].get("next_difficulty"),
        "support_strategy": entry["decision"].get("support_strategy"),
        "found_exact_match": found_exact_match,
        "used_fallback": used_fallback,
        "latency_ms": float(latency_ms),
    }


@app.post("/validate_decision", response_model=ValidationResponse)
def validate_decision(state: LearnerState, repeats: int = 20):
    """
    Deterministic replay validation for the same input state.
    Repeats the exact lookup multiple times and reports whether the
    returned action remains identical across runs.
    """
    if repeats < 1:
        raise HTTPException(status_code=400, detail="repeats must be >= 1")

    state_list = _state_to_list(state)

    actions = []
    latencies = []
    used_fallback_count = 0
    reference_key = None
    reference_exact = True

    for _ in range(repeats):
        start = time.perf_counter()

        key, entry, found_exact_match, used_fallback = _resolve_decision(
            state_list=state_list,
            policy_table=POLICY_TABLE,
            metadata=POLICY_METADATA,
        )

        if entry is None:
            raise HTTPException(
                status_code=404,
                detail="No matching policy entry found for the provided state.",
            )

        latency_ms = (time.perf_counter() - start) * 1000.0

        if reference_key is None:
            reference_key = key
            reference_exact = found_exact_match

        actions.append(int(entry["action"]))
        latencies.append(float(latency_ms))
        if used_fallback:
            used_fallback_count += 1

    identical = all(a == actions[0] for a in actions)

    return {
        "key": reference_key,
        "repeats": int(repeats),
        "identical": bool(identical),
        "found_exact_match": bool(reference_exact),
        "used_fallback_count": int(used_fallback_count),
        "action": int(actions[0]),
        "mean_latency_ms": float(sum(latencies) / len(latencies)),
    }


@app.post("/validate_state_batch", response_model=BatchValidationResponse)
def validate_state_batch(states: List[LearnerState]):
    """
    Batch validation endpoint for controlled runtime robustness checks.
    Useful for stress tests, edge-case state sweeps, and export lookup diagnostics.
    """
    results = []

    for idx, state in enumerate(states):
        start = time.perf_counter()
        state_list = _state_to_list(state)

        key, entry, found_exact_match, used_fallback = _resolve_decision(
            state_list=state_list,
            policy_table=POLICY_TABLE,
            metadata=POLICY_METADATA,
        )

        latency_ms = (time.perf_counter() - start) * 1000.0

        if entry is None:
            results.append(
                {
                    "index": idx,
                    "key": None,
                    "found_exact_match": False,
                    "used_fallback": True,
                    "success": False,
                    "action": None,
                    "latency_ms": float(latency_ms),
                    "detail": "No matching policy entry found.",
                }
            )
            continue

        results.append(
            {
                "index": idx,
                "key": key,
                "found_exact_match": found_exact_match,
                "used_fallback": used_fallback,
                "success": True,
                "action": int(entry["action"]),
                "latency_ms": float(latency_ms),
                "detail": None,
            }
        )

    return {
        "count": len(results),
        "results": results,
    }