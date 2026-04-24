from typing import Any, Dict, Optional

from experiments.run_experiments import run_baseline_comparison as _run_baseline_comparison_core


def run_baseline_comparison(
    agent,
    env,
    logger=None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Thin wrapper around the unified baseline comparison pipeline.

    Baselines included:
    - PPO policy
    - Random policy
    - Static policy
    - Rule-based policy

    Returns:
        Dict containing per-policy rewards and summary statistics.
    """
    print("🔬 Running baseline comparison wrapper...")

    return _run_baseline_comparison_core(
        agent=agent,
        env=env,
        logger=logger,
        config=config or {},
    )