import os
import json
import numpy as np
import torch
import matplotlib.pyplot as plt


class HeatmapGenerator:
    """
    Helper class for policy-action visualization over discretized state grids.

    Notes:
    - Uses deterministic action selection from the trained agent.
    - Intended as a visualization helper, not as a core evaluation module.
    """

    ACTION_LABELS = {
        0: "Rest",
        1: "Easy task",
        2: "Medium task",
        3: "Hard task",
        4: "Motivation boost",
        5: "Flow task",
    }

    def __init__(self, agent, output_dir, resolution=0.25, device=None):
        self.agent = agent
        self.output_dir = output_dir
        self.resolution = float(resolution)
        self.device = device if device is not None else next(agent.parameters()).device

        os.makedirs(self.output_dir, exist_ok=True)

    def _to_tensor(self, state):
        return torch.tensor(state, dtype=torch.float32, device=self.device)

    def _get_action_value(self, state):
        """
        Deterministic policy lookup for visualization.
        """
        state_tensor = self._to_tensor(state)
        return int(self.agent.select_action_deterministic(state_tensor))

    def _get_grid_values(self):
        values = np.arange(0.0, 1.0 + self.resolution, self.resolution, dtype=np.float32)
        return np.clip(values, 0.0, 1.0)

    def _save_metadata(self, filename, data):
        path = os.path.join(self.output_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def generate_comprehensive_heatmap(self):
        """
        Aggregate action preferences across flow/performance for each (eng, mot) pair.
        Returns:
            heatmap array, grid values
        """
        values = self._get_grid_values()
        heatmap = np.zeros((len(values), len(values)), dtype=np.float32)

        for i, eng in enumerate(values):
            for j, mot in enumerate(values):
                actions = []
                for flow in values:
                    for perf in values:
                        state = [float(eng), float(mot), float(flow), float(perf)]
                        action = self._get_action_value(state)
                        actions.append(action)

                heatmap[i, j] = float(np.mean(actions))

        plt.figure(figsize=(8, 6))
        plt.imshow(
            heatmap,
            origin="lower",
            aspect="auto",
            vmin=0,
            vmax=max(self.ACTION_LABELS.keys()),
        )
        cbar = plt.colorbar(label="Average Selected Action")
        cbar.set_ticks(list(self.ACTION_LABELS.keys()))
        plt.xlabel("Motivation")
        plt.ylabel("Engagement")
        plt.title("Comprehensive Policy Action Map")
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, "comprehensive_heatmap.png"))
        plt.close()

        self._save_metadata(
            "comprehensive_heatmap_metadata.json",
            {
                "type": "comprehensive",
                "resolution": self.resolution,
                "x_axis": "motivation",
                "y_axis": "engagement",
                "aggregated_over": ["flow", "performance"],
                "action_labels": self.ACTION_LABELS,
            },
        )

        print("✅ Comprehensive heatmap saved")
        return heatmap, values

    def generate_selected_heatmaps(self, fixed_conditions=None):
        """
        Generate 2D action maps over (eng, mot) while fixing (flow, perf).

        Returns:
            list of dicts with keys:
                - flow
                - performance
                - heatmap
                - values
        """
        values = self._get_grid_values()
        outputs = []

        if fixed_conditions is None:
            fixed_conditions = [
                (0.2, 0.2),
                (0.8, 0.2),
                (0.2, 0.8),
                (0.8, 0.8),
                (0.5, 0.5),
            ]

        for idx, (flow, perf) in enumerate(fixed_conditions):
            heatmap = np.zeros((len(values), len(values)), dtype=np.float32)

            for i, eng in enumerate(values):
                for j, mot in enumerate(values):
                    state = [float(eng), float(mot), float(flow), float(perf)]
                    action = self._get_action_value(state)
                    heatmap[i, j] = float(action)

            plt.figure(figsize=(6, 5))
            plt.imshow(
                heatmap,
                origin="lower",
                aspect="auto",
                vmin=0,
                vmax=max(self.ACTION_LABELS.keys()),
            )
            cbar = plt.colorbar(label="Selected Action")
            cbar.set_ticks(list(self.ACTION_LABELS.keys()))
            plt.xlabel("Motivation")
            plt.ylabel("Engagement")
            plt.title(f"Policy Action Map {idx + 1} (Flow={flow:.2f}, Perf={perf:.2f})")
            plt.tight_layout()
            plt.savefig(os.path.join(self.output_dir, f"selected_heatmap_{idx + 1}.png"))
            plt.close()

            outputs.append(
                {
                    "flow": float(flow),
                    "performance": float(perf),
                    "heatmap": heatmap,
                    "values": values,
                }
            )

        self._save_metadata(
            "selected_heatmaps_metadata.json",
            {
                "type": "selected",
                "resolution": self.resolution,
                "x_axis": "motivation",
                "y_axis": "engagement",
                "fixed_conditions": [
                    {"flow": float(flow), "performance": float(perf)}
                    for flow, perf in fixed_conditions
                ],
                "action_labels": self.ACTION_LABELS,
            },
        )

        print("✅ Selected heatmaps saved")
        return outputs