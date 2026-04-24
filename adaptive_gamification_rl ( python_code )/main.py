import os
from pathlib import Path
from typing import Dict, Any, List

import yaml
import torch

from environment.learner_env import LearnerEnv
from agent.ppo_agent import PPOAgent
from training.train import train_agent
from logger.telemetry import Logger
from logger.heatmap_generator import HeatmapGenerator
from export.export_model import export_model
from export.export_policy_json import (
    export_policy_to_json,
    load_policy_table,
)
from experiments.run_experiments import (
    run_baseline_comparison,
    run_ablation_study,
    run_profile_validation,
    run_scenario_validation,
    run_runtime_determinism_tests,
    run_runtime_robustness_tests,
)
from utils.helpers import set_seed, get_device


def load_config(path="configs/config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def ensure_directories(config):
    results_dir = config.get("results_dir", "results")
    export_dir = config.get("export_dir", "export")
    model_dir = config.get("model_dir", "checkpoints")

    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(export_dir, exist_ok=True)
    os.makedirs(model_dir, exist_ok=True)

    return results_dir, export_dir, model_dir


def build_agent(config):
    return PPOAgent(
        num_states=config["num_states"],
        num_actions=config["num_actions"],
        lr=config.get("lr", 1e-3),
        hidden_sizes=tuple(config.get("hidden_sizes", [128, 64])),
        activation=config.get("activation", "relu"),
    )


def build_validation_scenarios(config) -> List[Dict[str, Any]]:
    """
    Convert config scenario names into structured validation scenarios.
    """
    scenario_names = config.get("validation_scenarios", [])

    scenario_map = {
        "standard_progressive": {
            "id": "standard_progressive",
            "name": "Standard Progressive Learning",
            "profile": "slow_consistent",
            "episodes": int(config.get("scenario_eval", {}).get("episodes_per_scenario", 100)),
            "max_steps": int(config.get("max_steps_per_episode", 50)),
        },
        "recovery_after_drop": {
            "id": "recovery_after_drop",
            "name": "Recovery After Performance Drop",
            "profile": "recovery",
            "episodes": int(config.get("scenario_eval", {}).get("episodes_per_scenario", 100)),
            "max_steps": int(config.get("max_steps_per_episode", 50)),
        },
        "high_performance_progression": {
            "id": "high_performance_progression",
            "name": "High-Performance Fast Progression",
            "profile": "stable_high",
            "episodes": int(config.get("scenario_eval", {}).get("episodes_per_scenario", 100)),
            "max_steps": int(config.get("max_steps_per_episode", 50)),
        },
        "fluctuating_behavior": {
            "id": "fluctuating_behavior",
            "name": "Fluctuating Interaction Behavior",
            "profile": "fluctuating",
            "episodes": int(config.get("scenario_eval", {}).get("episodes_per_scenario", 100)),
            "max_steps": int(config.get("max_steps_per_episode", 50)),
        },
    }

    scenarios = []
    for name in scenario_names:
        if name in scenario_map:
            scenarios.append(scenario_map[name])

    return scenarios


def build_test_states(config):
    """
    Representative fixed states for deterministic replay checks.
    """
    decimals = int(config.get("export_state_decimals", 2))
    states = [
        [0.25, 0.25, 0.25, 0.25],
        [0.50, 0.50, 0.50, 0.50],
        [0.75, 0.75, 0.75, 0.75],
        [0.35, 0.40, 0.30, 0.45],
        [0.70, 0.55, 0.80, 0.72],
    ]

    def encode_key(state):
        return (
            f"eng={state[0]:.{decimals}f}|"
            f"mot={state[1]:.{decimals}f}|"
            f"flow={state[2]:.{decimals}f}|"
            f"perf={state[3]:.{decimals}f}"
        )

    return [(encode_key(state), state) for state in states]


def build_robustness_cases():
    """
    Controlled edge and perturbed cases for runtime robustness checks.
    """
    return [
        {"id": "exact_mid", "type": "exact_grid", "state": [0.50, 0.50, 0.50, 0.50]},
        {"id": "low_edge", "type": "edge_low", "state": [0.00, 0.00, 0.00, 0.00]},
        {"id": "high_edge", "type": "edge_high", "state": [1.00, 1.00, 1.00, 1.00]},
        {"id": "near_grid_1", "type": "near_grid", "state": [0.52, 0.49, 0.51, 0.48]},
        {"id": "near_grid_2", "type": "near_grid", "state": [0.73, 0.76, 0.24, 0.27]},
        {"id": "imbalanced_case", "type": "stress_case", "state": [0.18, 0.22, 0.78, 0.81]},
    ]


def run_single_seed(seed, config, results_dir, export_dir, model_dir):
    print(f"\n🔹 Running experiment with seed = {seed}")

    reproducibility_info = set_seed(seed)

    seed_config = dict(config)
    seed_config["seed"] = seed

    device = get_device(seed_config.get("device", "cpu"))
    seed_config["device"] = str(device)

    env = LearnerEnv(seed_config)
    agent = build_agent(seed_config)

    logger = Logger(
        output_dir=os.path.join(results_dir, f"seed_{seed}"),
        num_actions=seed_config["num_actions"],
        num_selected_heatmaps=seed_config.get("num_selected_heatmaps", 5),
    )

    # -------------------------
    # Train
    # -------------------------
    train_result = train_agent(
        agent=agent,
        env=env,
        config=seed_config,
        logger=logger,
        seed=seed,
    )

    trained_agent = train_result["agent"]
    trained_env = train_result["env"]
    training_history = train_result["training_history"]

    # -------------------------
    # Export training artifacts
    # -------------------------
    logger.export_all_training_artifacts()

    # -------------------------
    # Export policy heatmaps
    # -------------------------
    heatmap_generator = HeatmapGenerator(
        agent=trained_agent,
        output_dir=logger.output_dir,
        resolution=seed_config.get("export_resolution", 0.25),
        device=device,
    )
    heatmap_generator.generate_comprehensive_heatmap()
    heatmap_generator.generate_selected_heatmaps()

    # -------------------------
    # Evaluation: baselines
    # -------------------------
    baseline_results = run_baseline_comparison(
        agent=trained_agent,
        env=trained_env,
        logger=logger,
        config=seed_config,
    )
    logger.plot_baseline_means(baseline_results)

    # -------------------------
    # Evaluation: action suppression analysis
    # -------------------------
    ablation_results = run_ablation_study(
        agent=trained_agent,
        env=trained_env,
        logger=logger,
        config=seed_config,
    )

    # -------------------------
    # Export trained model
    # -------------------------
    model_filename = seed_config.get("export_model_filename", "ppo_agent.pt")
    model_name_stem = Path(model_filename).stem
    model_path = os.path.join(model_dir, f"{model_name_stem}_seed_{seed}.pt")

    export_model(
        agent=trained_agent,
        path=model_path,
        export_torchscript=True,
        metadata={
            "seed": seed,
            "num_states": seed_config["num_states"],
            "num_actions": seed_config["num_actions"],
            "episodes": seed_config["episodes"],
            "device": seed_config.get("device", "cpu"),
            "policy_export_resolution": seed_config.get("export_resolution", 0.25),
            "policy_state_decimals": seed_config.get("export_state_decimals", 2),
            "reproducibility": reproducibility_info,
        },
    )

    # -------------------------
    # Export deterministic policy JSON
    # -------------------------
    policy_filename = seed_config.get("export_policy_filename", "adaptive_policy.json")
    policy_name_stem = Path(policy_filename).stem
    policy_path = os.path.join(export_dir, f"{policy_name_stem}_seed_{seed}.json")

    exported_policy = export_policy_to_json(
        agent=trained_agent,
        path=policy_path,
        resolution=seed_config.get("export_resolution", 0.25),
        decimals=seed_config.get("export_state_decimals", 2),
        device=device,
    )

    print(f"✅ Results for seed {seed} saved successfully.")

    return {
        "seed": seed,
        "train_result": train_result,
        "training_history": training_history,
        "reward_history": train_result["episode_rewards"],
        "baseline_results": baseline_results,
        "ablation_results": ablation_results,
        "model_path": model_path,
        "policy_path": policy_path,
        "exported_policy": exported_policy,
        "logger_output_dir": logger.output_dir,
        "reproducibility": reproducibility_info,
    }


def main():
    config = load_config("configs/config.yaml")
    results_dir, export_dir, model_dir = ensure_directories(config)

    seeds = config.get("seeds", [config.get("seed", 42)])
    all_results = []

    # ---------------------------------------------------------
    # Per-seed training/evaluation
    # ---------------------------------------------------------
    for seed in seeds:
        result = run_single_seed(
            seed=seed,
            config=config,
            results_dir=results_dir,
            export_dir=export_dir,
            model_dir=model_dir,
        )
        all_results.append(result)

    # ---------------------------------------------------------
    # Multi-seed aggregation
    # ---------------------------------------------------------
    root_logger = Logger(
        output_dir=os.path.join(results_dir, "aggregate"),
        num_actions=config["num_actions"],
        num_selected_heatmaps=config.get("num_selected_heatmaps", 5),
    )

    multi_seed_results = []
    reward_histories = []

    for result in all_results:
        reward_histories.append(result["reward_history"])

        final_eval = result["baseline_results"]["ppo"]["summary"]
        multi_seed_results.append(
            {
                "seed": result["seed"],
                "train_result": {
                    "episode_rewards": result["reward_history"],
                },
                "eval_result": final_eval,
                "final_mean_reward": final_eval.get("mean_reward"),
            }
        )

    root_logger.save_multi_seed_results(multi_seed_results)
    root_logger.plot_multi_seed_reward_mean_std(reward_histories)

    # ---------------------------------------------------------
    # Extended validation on reference seed (first seed)
    # ---------------------------------------------------------
    reference_seed = seeds[0]
    print(f"\n🔎 Running extended validation using reference seed = {reference_seed}")

    reference_config = dict(config)
    reference_config["seed"] = reference_seed
    device = get_device(reference_config.get("device", "cpu"))

    reference_env = LearnerEnv(reference_config)
    reference_agent = build_agent(reference_config)
    reference_agent.load(all_results[0]["model_path"], map_location=device, load_optimizer=False)
    reference_agent.to(device)
    reference_agent.eval()

    def env_factory():
        return LearnerEnv(reference_config)

    profiles = reference_config.get("validation_profiles", [])
    profile_episodes = int(reference_config.get("profile_eval", {}).get("episodes_per_profile", 200))

    profile_results = run_profile_validation(
        env_factory=env_factory,
        agent=reference_agent,
        profiles=profiles,
        episodes=profile_episodes,
        device=device,
    )
    root_logger.save_profile_results(profile_results)
    root_logger.plot_profile_comparison(profile_results)

    scenarios = build_validation_scenarios(reference_config)
    scenario_results = run_scenario_validation(
        env_factory=env_factory,
        agent=reference_agent,
        scenarios=scenarios,
        device=device,
    )
    root_logger.save_scenario_results(scenario_results)
    root_logger.plot_scenario_comparison(scenario_results)

    # ---------------------------------------------------------
    # Runtime determinism / robustness tests using exported policy
    # ---------------------------------------------------------
    policy_table = load_policy_table(all_results[0]["policy_path"])
    decimals = int(reference_config.get("export_state_decimals", 2))
    export_resolution = float(reference_config.get("export_resolution", 0.25))

    def snap(v):
        return round(round(v / export_resolution) * export_resolution, decimals)

    def encode_state_key(state):
        return (
            f"eng={state[0]:.{decimals}f}|"
            f"mot={state[1]:.{decimals}f}|"
            f"flow={state[2]:.{decimals}f}|"
            f"perf={state[3]:.{decimals}f}"
        )

    def policy_lookup_fn(state_payload):
        exact_key = encode_state_key(state_payload)
        entry = policy_table.get(exact_key)

        found_exact_match = True
        used_fallback = False

        if entry is None:
            found_exact_match = False
            used_fallback = True
            snapped_state = [snap(v) for v in state_payload]
            fallback_key = encode_state_key(snapped_state)
            entry = policy_table.get(fallback_key)
            if entry is None:
                return None
            exact_key = fallback_key

        return {
            "key": exact_key,
            "found_exact_match": found_exact_match,
            "used_fallback": used_fallback,
            "action": int(entry["action"]),
            "action_label": entry.get("action_label"),
            "decision_type": entry.get("decision", {}).get("decision_type"),
            "support_strategy": entry.get("decision", {}).get("support_strategy"),
        }

    test_states = build_test_states(reference_config)
    replay_runs = int(reference_config.get("runtime_eval", {}).get("replay_runs", 100))
    determinism_results = run_runtime_determinism_tests(
        policy_lookup_fn=policy_lookup_fn,
        test_states=test_states,
        repeats=replay_runs,
    )
    root_logger.save_replay_results(determinism_results)
    root_logger.plot_replay_consistency(determinism_results)

    robustness_cases = build_robustness_cases()
    robustness_results = run_runtime_robustness_tests(
        policy_lookup_fn=policy_lookup_fn,
        robustness_cases=robustness_cases,
    )
    root_logger.save_robustness_results(robustness_results)
    root_logger.plot_robustness_success(robustness_results)

    print("\n🎉 All experiments and extended validation completed successfully.")
    return {
        "per_seed_results": all_results,
        "multi_seed_results": multi_seed_results,
        "profile_results": profile_results,
        "scenario_results": scenario_results,
        "determinism_results": determinism_results,
        "robustness_results": robustness_results,
    }


if __name__ == "__main__":
    main()