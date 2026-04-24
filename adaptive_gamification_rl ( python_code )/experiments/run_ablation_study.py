from typing import Any, Dict, Optional

from experiments.run_experiments import run_ablation_study as _run_ablation_study_core


def run_ablation_study(
    agent,
    env,
    logger=None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Thin wrapper around the unified ablation / action suppression pipeline.

    Note:
    The current implementation is best described as:
        Action Suppression Analysis
    unless separate ablated models are retrained.

    Returns:
        Dict containing:
        - full_policy results
        - suppressed action variants
        - summary statistics
    """
    print("🧪 Running ablation wrapper...")

    return _run_ablation_study_core(
        agent=agent,
        env=env,
        logger=logger,
        config=config or {},
    )