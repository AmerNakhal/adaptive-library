import os
import csv
import json
from collections import defaultdict
from typing import Dict, Any, List, Optional

import numpy as np
import matplotlib.pyplot as plt


class Logger:
    """
    Structured experiment logger for:
    - step-level training logs
    - episode-level training summaries
    - baseline comparison results
    - action suppression / ablation results
    - multi-seed validation
    - profile validation
    - scenario validation
    - runtime metrics / replay / robustness
    - plots and exported summaries
    """

    def __init__(
        self,
        output_dir: str = "results/seed_0",
        num_actions: int = 6,
        num_selected_heatmaps: int = 5,
    ):
        self.output_dir = output_dir
        self.num_actions = int(num_actions)
        self.num_selected_heatmaps = int(num_selected_heatmaps)

        os.makedirs(self.output_dir, exist_ok=True)

        # Step-level logs
        self.step_logs: List[Dict[str, Any]] = []

        # Episode-level summaries
        self.episode_logs: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Generic helpers
    # ------------------------------------------------------------------
    def _path(self, filename: str) -> str:
        return os.path.join(self.output_dir, filename)

    def _save_json(self, filename: str, data: Any):
        path = self._path(filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✅ JSON saved to {path}")

    def _save_csv_rows(self, filename: str, header: List[str], rows: List[List[Any]]):
        path = self._path(filename)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
        print(f"✅ CSV saved to {path}")

    def _safe_mean(self, values):
        arr = np.array(values, dtype=np.float32)
        return float(np.mean(arr)) if len(arr) > 0 else 0.0

    def _safe_std(self, values):
        arr = np.array(values, dtype=np.float32)
        return float(np.std(arr)) if len(arr) > 0 else 0.0

    # ------------------------------------------------------------------
    # Training logs
    # ------------------------------------------------------------------
    def log_step(self, episode, step, state, action, reward, reward_components=None):
        state_list = list(state)

        record = {
            "episode": int(episode),
            "step": int(step),
            "eng": float(state_list[0]) if len(state_list) > 0 else None,
            "mot": float(state_list[1]) if len(state_list) > 1 else None,
            "flow": float(state_list[2]) if len(state_list) > 2 else None,
            "perf": float(state_list[3]) if len(state_list) > 3 else None,
            "action": int(action),
            "reward": float(reward),
        }

        if reward_components is not None:
            for k, v in reward_components.items():
                if isinstance(v, (int, float, np.floating)):
                    record[f"reward_{k}"] = float(v)

        self.step_logs.append(record)

    def log_episode(
            self,
            episode,
            episode_reward,
            episode_length,
            policy_loss,
            value_loss,
            entropy,
            total_loss,
            mean_advantage,
            mean_return,
            final_state,
            moving_avg_reward: Optional[float] = None,
            seed: Optional[int] = None,
            profile_name: Optional[str] = None,
            scenario_name: Optional[str] = None,
    ):
        final_state = list(final_state)

        record = {
            "episode": int(episode),
            "episode_reward": float(episode_reward),
            "episode_length": int(episode_length),
            "policy_loss": float(policy_loss),
            "value_loss": float(value_loss),
            "entropy": float(entropy),
            "total_loss": float(total_loss),
            "mean_advantage": float(mean_advantage),
            "mean_return": float(mean_return),
            "final_eng": float(final_state[0]) if len(final_state) > 0 else None,
            "final_mot": float(final_state[1]) if len(final_state) > 1 else None,
            "final_flow": float(final_state[2]) if len(final_state) > 2 else None,
            "final_perf": float(final_state[3]) if len(final_state) > 3 else None,
            "moving_avg_reward": float(moving_avg_reward) if moving_avg_reward is not None else None,
            "seed": seed,
            "profile_name": profile_name,
            "scenario_name": scenario_name,
        }

        self.episode_logs.append(record)

    def export_training_step_csv(self):
        if not self.step_logs:
            print("⚠️ No step logs to export.")
            return

        keys = list(self.step_logs[0].keys())
        rows = [[entry.get(k) for k in keys] for entry in self.step_logs]
        self._save_csv_rows("training_step_log.csv", keys, rows)

    def export_training_episode_csv(self):
        if not self.episode_logs:
            print("⚠️ No episode logs to export.")
            return

        keys = list(self.episode_logs[0].keys())
        rows = [[entry.get(k) for k in keys] for entry in self.episode_logs]
        self._save_csv_rows("training_episode_log.csv", keys, rows)

    def export_training_summary_json(self):
        if not self.episode_logs:
            print("⚠️ No episode logs to summarize.")
            return

        rewards = np.array([e["episode_reward"] for e in self.episode_logs], dtype=np.float32)
        lengths = np.array([e["episode_length"] for e in self.episode_logs], dtype=np.float32)
        entropies = np.array([e["entropy"] for e in self.episode_logs], dtype=np.float32)

        summary = {
            "num_episodes": int(len(self.episode_logs)),
            "reward_summary": {
                "mean": float(np.mean(rewards)),
                "std": float(np.std(rewards)),
                "min": float(np.min(rewards)),
                "max": float(np.max(rewards)),
                "median": float(np.median(rewards)),
            },
            "episode_length_summary": {
                "mean": float(np.mean(lengths)),
                "std": float(np.std(lengths)),
                "min": float(np.min(lengths)),
                "max": float(np.max(lengths)),
            },
            "entropy_summary": {
                "mean": float(np.mean(entropies)),
                "std": float(np.std(entropies)),
                "min": float(np.min(entropies)),
                "max": float(np.max(entropies)),
            },
        }

        self._save_json("training_summary.json", summary)

    # ------------------------------------------------------------------
    # Training plots
    # ------------------------------------------------------------------
    def plot_reward_curve(self):
        if not self.episode_logs:
            print("⚠️ No episode logs available for reward curve.")
            return

        episodes = [e["episode"] for e in self.episode_logs]
        rewards = [e["episode_reward"] for e in self.episode_logs]

        plt.figure()
        plt.plot(episodes, rewards)
        plt.xlabel("Episode")
        plt.ylabel("Total Reward")
        plt.title("Reward Curve")
        plt.tight_layout()
        plt.savefig(self._path("reward_curve.png"))
        plt.close()
        print("✅ Reward curve saved")

    def plot_loss_curves(self):
        if not self.episode_logs:
            print("⚠️ No episode logs available for loss curves.")
            return

        episodes = [e["episode"] for e in self.episode_logs]
        policy_loss = [e["policy_loss"] for e in self.episode_logs]
        value_loss = [e["value_loss"] for e in self.episode_logs]
        total_loss = [e["total_loss"] for e in self.episode_logs]

        plt.figure()
        plt.plot(episodes, policy_loss, label="Policy Loss")
        plt.plot(episodes, value_loss, label="Value Loss")
        plt.plot(episodes, total_loss, label="Total Loss")
        plt.xlabel("Episode")
        plt.ylabel("Loss")
        plt.title("Training Loss Curves")
        plt.legend()
        plt.tight_layout()
        plt.savefig(self._path("loss_curves.png"))
        plt.close()
        print("✅ Loss curves saved")

    def plot_entropy_curve(self):
        if not self.episode_logs:
            print("⚠️ No episode logs available for entropy curve.")
            return

        episodes = [e["episode"] for e in self.episode_logs]
        entropy = [e["entropy"] for e in self.episode_logs]

        plt.figure()
        plt.plot(episodes, entropy)
        plt.xlabel("Episode")
        plt.ylabel("Entropy")
        plt.title("Policy Entropy Curve")
        plt.tight_layout()
        plt.savefig(self._path("entropy_curve.png"))
        plt.close()
        print("✅ Entropy curve saved")

    def plot_state_trajectories(self):
        if not self.step_logs:
            print("⚠️ No step logs available for state trajectories.")
            return

        eng = [s["eng"] for s in self.step_logs]
        mot = [s["mot"] for s in self.step_logs]
        flow = [s["flow"] for s in self.step_logs]
        perf = [s["perf"] for s in self.step_logs]

        plt.figure()
        plt.plot(eng, label="engagement")
        plt.plot(mot, label="motivation")
        plt.plot(flow, label="flow")
        plt.plot(perf, label="performance")
        plt.legend()
        plt.title("State Trajectories")
        plt.xlabel("Training Step")
        plt.ylabel("Value")
        plt.tight_layout()
        plt.savefig(self._path("state_trajectories.png"))
        plt.close()
        print("✅ State trajectories saved")

    def plot_action_distribution(self):
        if not self.step_logs:
            print("⚠️ No step logs available for action distribution.")
            return

        action_counts = defaultdict(int)
        for entry in self.step_logs:
            action_counts[entry["action"]] += 1

        xs = sorted(action_counts.keys())
        ys = [action_counts[x] for x in xs]

        plt.figure()
        plt.bar(xs, ys)
        plt.xlabel("Action")
        plt.ylabel("Frequency")
        plt.title("Action Distribution")
        plt.tight_layout()
        plt.savefig(self._path("action_distribution.png"))
        plt.close()
        print("✅ Action distribution saved")

    # ------------------------------------------------------------------
    # Baseline comparison
    # ------------------------------------------------------------------
    def save_baseline_results(self, results: Dict[str, Any]):
        self._save_json("baseline_results.json", results)

    def save_baseline_per_episode(
        self,
        ppo_rewards,
        random_rewards,
        static_rewards,
        rule_based_rewards,
    ):
        max_len = max(
            len(ppo_rewards),
            len(random_rewards),
            len(static_rewards),
            len(rule_based_rewards),
        )

        rows = []
        for i in range(max_len):
            rows.append([
                i + 1,
                ppo_rewards[i] if i < len(ppo_rewards) else "",
                random_rewards[i] if i < len(random_rewards) else "",
                static_rewards[i] if i < len(static_rewards) else "",
                rule_based_rewards[i] if i < len(rule_based_rewards) else "",
            ])

        self._save_csv_rows(
            "baseline_per_episode.csv",
            ["Episode", "PPO", "Random", "Static", "RuleBased"],
            rows,
        )

    def plot_baseline_curve(
        self,
        ppo_rewards,
        random_rewards,
        static_rewards,
        rule_based_rewards,
    ):
        plt.figure(figsize=(10, 5))
        plt.plot(range(1, len(ppo_rewards) + 1), ppo_rewards, label="PPO")
        plt.plot(range(1, len(random_rewards) + 1), random_rewards, label="Random")
        plt.plot(range(1, len(static_rewards) + 1), static_rewards, label="Static")
        plt.plot(range(1, len(rule_based_rewards) + 1), rule_based_rewards, label="Rule-based")
        plt.xlabel("Episode")
        plt.ylabel("Total Reward")
        plt.title("Baseline Comparison per Episode")
        plt.legend()
        plt.tight_layout()
        plt.savefig(self._path("baseline_comparison_curve.png"))
        plt.close()
        print("✅ Baseline comparison curve saved")

    def plot_baseline_means(self, results: Dict[str, Any]):
        names = []
        means = []

        for name in ["ppo", "random", "static", "rule_based", "enhanced_rule_based"]:
            if name in results and "summary" in results[name]:
                names.append(name)
                means.append(results[name]["summary"]["mean_reward"])

        if not names:
            print("⚠️ No baseline summaries available for bar plot.")
            return

        plt.figure()
        plt.bar(names, means)
        plt.xlabel("Policy")
        plt.ylabel("Mean Reward")
        plt.title("Baseline Mean Reward Comparison")
        plt.tight_layout()
        plt.savefig(self._path("baseline_mean_rewards.png"))
        plt.close()
        print("✅ Baseline mean reward comparison saved")

    # ------------------------------------------------------------------
    # Ablation / action suppression
    # ------------------------------------------------------------------
    def save_ablation_results(self, ablation_dict: Dict[str, Any]):
        self._save_json("ablation_results.json", ablation_dict)

        if "suppressed_actions" not in ablation_dict:
            print("⚠️ No 'suppressed_actions' found in ablation results for CSV export.")
            return

        rows = []
        for key, value in ablation_dict["suppressed_actions"].items():
            rows.append([
                key,
                value.get("suppressed_action"),
                value.get("replacement_action"),
                value.get("summary", {}).get("mean_reward"),
                value.get("summary", {}).get("std_reward"),
                value.get("mean_reward_drop_vs_full"),
            ])

        self._save_csv_rows(
            "ablation_results.csv",
            [
                "variant",
                "suppressed_action",
                "replacement_action",
                "mean_reward",
                "std_reward",
                "mean_reward_drop_vs_full",
            ],
            rows,
        )

    def plot_ablation_results(self, ablation_dict: Dict[str, Any]):
        if "suppressed_actions" not in ablation_dict:
            print("⚠️ No suppression results available for plotting.")
            return

        labels = []
        drops = []

        for key, value in ablation_dict["suppressed_actions"].items():
            labels.append(key)
            drops.append(value.get("mean_reward_drop_vs_full", 0.0))

        plt.figure(figsize=(10, 5))
        plt.bar(labels, drops)
        plt.xlabel("Suppressed Action Variant")
        plt.ylabel("Mean Reward Drop vs Full Policy")
        plt.title("Action Suppression Analysis")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(self._path("ablation_reward_drop.png"))
        plt.close()
        print("✅ Ablation reward-drop plot saved")

    # ------------------------------------------------------------------
    # Multi-seed validation
    # ------------------------------------------------------------------
    def save_multi_seed_results(self, results: List[Dict[str, Any]]):
        self._save_json("multi_seed_results.json", results)

        rows = []
        for item in results:
            train_result = item.get("train_result", {}) or {}
            eval_result = item.get("eval_result", {}) or {}

            rows.append([
                item.get("seed"),
                item.get("final_mean_reward"),
                eval_result.get("std_reward"),
                len(train_result.get("episode_rewards", [])) if isinstance(train_result, dict) else "",
            ])

        self._save_csv_rows(
            "multi_seed_summary.csv",
            ["seed", "final_mean_reward", "eval_std_reward", "num_training_episodes"],
            rows,
        )

    def plot_multi_seed_reward_mean_std(self, reward_histories: List[List[float]]):
        if not reward_histories:
            print("⚠️ No multi-seed reward histories available for plotting.")
            return

        min_len = min(len(hist) for hist in reward_histories if hist)
        if min_len == 0:
            print("⚠️ Multi-seed reward histories are empty.")
            return

        trimmed = np.array([hist[:min_len] for hist in reward_histories], dtype=np.float32)
        mean_curve = np.mean(trimmed, axis=0)
        std_curve = np.std(trimmed, axis=0)

        xs = np.arange(1, min_len + 1)

        plt.figure(figsize=(10, 5))
        plt.plot(xs, mean_curve, label="Mean Reward")
        plt.fill_between(xs, mean_curve - std_curve, mean_curve + std_curve, alpha=0.25)
        plt.xlabel("Episode")
        plt.ylabel("Reward")
        plt.title("Multi-Seed Reward Mean ± Std")
        plt.legend()
        plt.tight_layout()
        plt.savefig(self._path("multi_seed_reward_mean_std.png"))
        plt.close()
        print("✅ Multi-seed mean/std plot saved")

    # ------------------------------------------------------------------
    # Profile validation
    # ------------------------------------------------------------------
    def save_profile_results(self, results: List[Dict[str, Any]]):
        self._save_json("profile_validation.json", results)

        rows = []
        for item in results:
            rows.append([
                item.get("profile"),
                item.get("episodes"),
                item.get("mean_reward"),
                item.get("std_reward"),
                item.get("min_reward"),
                item.get("max_reward"),
                item.get("median_reward"),
            ])

        self._save_csv_rows(
            "profile_validation.csv",
            [
                "profile",
                "episodes",
                "mean_reward",
                "std_reward",
                "min_reward",
                "max_reward",
                "median_reward",
            ],
            rows,
        )

    def plot_profile_comparison(self, results: List[Dict[str, Any]]):
        if not results:
            print("⚠️ No profile results available for plotting.")
            return

        labels = [item["profile"] for item in results]
        means = [item["mean_reward"] for item in results]

        plt.figure(figsize=(10, 5))
        plt.bar(labels, means)
        plt.xlabel("Profile")
        plt.ylabel("Mean Reward")
        plt.title("Profile-Based Validation Comparison")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(self._path("profile_comparison.png"))
        plt.close()
        print("✅ Profile comparison plot saved")

    # ------------------------------------------------------------------
    # Scenario validation
    # ------------------------------------------------------------------
    def save_scenario_results(self, results: List[Dict[str, Any]]):
        self._save_json("scenario_validation.json", results)

        rows = []
        for item in results:
            rows.append([
                item.get("scenario_id"),
                item.get("scenario_name"),
                item.get("profile"),
                item.get("episodes"),
                item.get("max_steps"),
                item.get("mean_reward"),
                item.get("std_reward"),
                item.get("min_reward"),
                item.get("max_reward"),
                item.get("median_reward"),
            ])

        self._save_csv_rows(
            "scenario_validation.csv",
            [
                "scenario_id",
                "scenario_name",
                "profile",
                "episodes",
                "max_steps",
                "mean_reward",
                "std_reward",
                "min_reward",
                "max_reward",
                "median_reward",
            ],
            rows,
        )

    def plot_scenario_comparison(self, results: List[Dict[str, Any]]):
        if not results:
            print("⚠️ No scenario results available for plotting.")
            return

        labels = [item["scenario_name"] for item in results]
        means = [item["mean_reward"] for item in results]

        plt.figure(figsize=(10, 5))
        plt.bar(labels, means)
        plt.xlabel("Scenario")
        plt.ylabel("Mean Reward")
        plt.title("Scenario-Based Validation Comparison")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(self._path("scenario_comparison.png"))
        plt.close()
        print("✅ Scenario comparison plot saved")

    # ------------------------------------------------------------------
    # Runtime metrics / replay / robustness
    # ------------------------------------------------------------------
    def save_runtime_metrics(self, results: List[Dict[str, Any]]):
        self._save_json("runtime_metrics.json", results)

        if not results:
            print("⚠️ No runtime metrics available for CSV export.")
            return

        keys = list(results[0].keys())
        rows = [[entry.get(k) for k in keys] for entry in results]
        self._save_csv_rows("runtime_metrics.csv", keys, rows)

    def plot_runtime_metrics(self, results: List[Dict[str, Any]], metric_name: str):
        if not results:
            print("⚠️ No runtime metrics available for plotting.")
            return

        labels = [str(item.get("label", idx)) for idx, item in enumerate(results)]
        values = [item.get(metric_name, 0.0) for item in results]

        plt.figure(figsize=(10, 5))
        plt.bar(labels, values)
        plt.xlabel("Case")
        plt.ylabel(metric_name)
        plt.title(f"Runtime Metric: {metric_name}")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(self._path(f"runtime_metric_{metric_name}.png"))
        plt.close()
        print(f"✅ Runtime metric plot saved for {metric_name}")

    def save_replay_results(self, results: List[Dict[str, Any]]):
        self._save_json("deterministic_replay.json", results)

        rows = []
        for item in results:
            rows.append([
                item.get("state_key"),
                item.get("repeats"),
                item.get("identical"),
            ])

        self._save_csv_rows(
            "deterministic_replay.csv",
            ["state_key", "repeats", "identical"],
            rows,
        )

    def plot_replay_consistency(self, results: List[Dict[str, Any]]):
        if not results:
            print("⚠️ No replay results available for plotting.")
            return

        labels = [str(item.get("state_key")) for item in results]
        values = [1 if item.get("identical") else 0 for item in results]

        plt.figure(figsize=(10, 5))
        plt.bar(labels, values)
        plt.xlabel("State Key")
        plt.ylabel("Identical Output (1=yes, 0=no)")
        plt.title("Deterministic Replay Consistency")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(self._path("replay_consistency.png"))
        plt.close()
        print("✅ Replay consistency plot saved")

    def save_robustness_results(self, results: List[Dict[str, Any]]):
        self._save_json("fallback_robustness.json", results)

        rows = []
        for item in results:
            rows.append([
                item.get("case_id"),
                item.get("case_type"),
                item.get("success"),
                json.dumps(item.get("output", {}), ensure_ascii=False),
            ])

        self._save_csv_rows(
            "fallback_robustness.csv",
            ["case_id", "case_type", "success", "output"],
            rows,
        )

    def plot_robustness_success(self, results: List[Dict[str, Any]]):
        if not results:
            print("⚠️ No robustness results available for plotting.")
            return

        labels = [str(item.get("case_id")) for item in results]
        values = [1 if item.get("success") else 0 for item in results]

        plt.figure(figsize=(10, 5))
        plt.bar(labels, values)
        plt.xlabel("Robustness Case")
        plt.ylabel("Success (1=yes, 0=no)")
        plt.title("Fallback Robustness Results")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(self._path("fallback_robustness.png"))
        plt.close()
        print("✅ Fallback robustness plot saved")

    # ------------------------------------------------------------------
    # Optional visualization helpers
    # ------------------------------------------------------------------
    def plot_comprehensive_heatmap(self):
        if not self.step_logs:
            print("⚠️ No step logs available for comprehensive heatmap.")
            return

        arr = np.array([
            [entry["eng"], entry["mot"], entry["flow"], entry["perf"]]
            for entry in self.step_logs
        ])

        heatmap = np.mean(arr, axis=0, keepdims=True)

        plt.figure()
        plt.imshow(heatmap.repeat(max(len(arr), 10), axis=0), cmap="hot", interpolation="nearest")
        plt.colorbar()
        plt.title("Comprehensive State Heatmap")
        plt.tight_layout()
        plt.savefig(self._path("comprehensive_heatmap.png"))
        plt.close()
        print("✅ Comprehensive heatmap saved")

    def plot_selected_heatmaps(self, num=None):
        if not self.step_logs:
            print("⚠️ No step logs available for selected heatmaps.")
            return

        if num is None:
            num = self.num_selected_heatmaps

        arr = np.array([
            [entry["eng"], entry["mot"], entry["flow"], entry["perf"]]
            for entry in self.step_logs
        ])

        if len(arr) == 0:
            print("⚠️ No state samples available for selected heatmaps.")
            return

        indices = np.linspace(0, len(arr) - 1, min(num, len(arr)), dtype=int)

        for i, idx in enumerate(indices):
            heatmap = arr[idx:idx + 1, :]

            plt.figure()
            plt.imshow(heatmap.repeat(10, axis=0), cmap="hot", interpolation="nearest")
            plt.colorbar()
            plt.title(f"Selected Heatmap {i + 1}")
            plt.tight_layout()
            plt.savefig(self._path(f"selected_heatmap_{i + 1}.png"))
            plt.close()

        print("✅ Selected heatmaps saved")

    # ------------------------------------------------------------------
    # Convenience export
    # ------------------------------------------------------------------
    def export_all_training_artifacts(self):
        self.export_training_step_csv()
        self.export_training_episode_csv()
        self.export_training_summary_json()
        self.plot_reward_curve()
        self.plot_loss_curves()
        self.plot_entropy_curve()
        self.plot_state_trajectories()
        self.plot_action_distribution()