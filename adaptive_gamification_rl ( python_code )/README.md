# Adaptive Reinforcement Learning Engine

This module contains the Python-based reinforcement learning pipeline used to train, evaluate, and export the adaptive policy executed later inside the Flutter deployment layer.

The system is designed as a **deployment-oriented RL pipeline** rather than an online-learning mobile runtime. Policy learning is performed offline in Python, the learned behavior is exported as a deterministic JSON lookup artifact, and the Flutter layer executes the exported policy at runtime.

---

## Overview

The reinforcement learning engine simulates learner interaction with an adaptive educational system and learns a policy for selecting adaptive interventions across repeated episodes.

The current implementation uses a deployment-aligned observable state defined as:

- engagement
- motivation
- flow
- performance

These observable variables are complemented by hidden internal environment dynamics such as fatigue, boredom, fatigue debt, recovery momentum, and phase bias. This design makes the training environment more realistic and less trivially solvable by simple static heuristics.

The final output of the Python pipeline is not only a trained PPO agent checkpoint, but also a deterministic exported JSON policy that is later consumed by the Flutter execution layer.

---

## Core Design Philosophy

The project follows a strict separation between:

- **offline policy learning** in Python
- **deterministic runtime execution** in Flutter

This separation provides several advantages:

- reproducibility
- deployment stability
- low runtime overhead
- easier inspection of exported policy decisions
- safer integration into cross-platform applications

Rather than retraining the model inside the deployed application, the system learns the policy offline, exports the learned behavior, and performs runtime decision lookup through a structured policy table.

---

## Reinforcement Learning Approach

The training pipeline is built around a **PPO-style actor-critic architecture** using:

- policy network (actor)
- value network (critic)
- generalized advantage estimation (GAE)
- clipped PPO objective
- minibatch policy updates

The agent supports:

- **stochastic action selection** during training
- **deterministic action selection** during evaluation and export

This distinction is important because runtime deployment uses deterministic policy execution, while training still benefits from stochastic exploration.

---

## Observable State Representation

The learner state is represented by four normalized observable variables:

- `engagement`
- `motivation`
- `flow`
- `performance`

Each value is normalized to the range:

- `0.0` to `1.0`

These variables represent the learner-facing deployment state used throughout:

- training-time policy learning
- policy export
- deployment-time state lookup

---

## Hidden Environment Dynamics

In addition to the observable state, the simulated environment maintains hidden internal dynamics that influence transitions and reward quality:

- `fatigue`
- `boredom`
- `fatigue_debt`
- `recovery_momentum`
- `phase_bias`
- short-term repetition pressure

These hidden variables are not exposed directly as the public RL state vector, but they influence how actions affect future learner behavior. Their purpose is to create:

- delayed consequences
- non-trivial trade-offs
- context-sensitive action quality
- reduced susceptibility to simplistic threshold-based heuristics

The environment is implemented in:

- `environment/learner_env.py`

---

## Action Space

The agent can choose one of six adaptive actions:

- `0` → Rest
- `1` → Easy Task
- `2` → Medium Task
- `3` → Hard Task
- `4` → Motivation Boost
- `5` → Flow Task

These actions are training-time adaptive interventions. During export and deployment, they are translated into deployment-oriented decision metadata, including difficulty-related recommendations and supportive strategy labels.

---

## Reward Design

The reward function combines weighted short-term improvements in the observable learner state with additional bonuses and penalties.

### Positive reward components

The reward encourages:

- improved engagement
- improved motivation
- improved flow
- improved performance
- remaining near productive target bands for flow and motivation

### Penalty components

The reward penalizes:

- challenge-skill mismatch
- overload under difficult actions
- highly imbalanced learner states
- repeated overuse of the same action
- fatigue debt accumulation
- learner-state collapse conditions

This reward design is intended to encourage policies that do not merely maximize immediate performance, but instead preserve learner stability and adaptive balance over time.

---

## Training Environment

The training environment simulates how a learner responds to adaptive interventions across repeated interaction steps.

The environment models:

- challenge-skill mismatch
- recovery vs progression regimes
- hidden delayed costs
- action repetition effects
- stochastic micro-variation in transitions

This makes the task substantially richer than a static one-step optimization problem and better aligned with sequential decision-making.

Implemented in:

- `environment/learner_env.py`

---

## Neural Network Architecture

The PPO agent consists of two neural subnetworks.

### Actor Network

The actor produces a categorical distribution over the available adaptive actions.

- Input: observable learner state (4 values)
- Output: action logits / action probabilities

### Critic Network

The critic estimates the value of the current learner state.

- Input: observable learner state
- Output: scalar state value estimate

Implemented in:

- `agent/ppo_agent.py`

---

## Training Pipeline

The training process follows this general workflow:

1. Initialize the learner environment
2. Initialize the PPO agent
3. Roll out full training episodes using stochastic action selection
4. Record states, actions, rewards, values, and log-probabilities
5. Compute GAE advantages and returns
6. Update actor and critic using PPO minibatch optimization
7. Repeat for the configured number of episodes
8. Export logs, metrics, and learned policy artifacts

Implemented in:

- `training/train.py`

---

## Evaluation Protocol

The project includes structured evaluation procedures for comparing the learned policy to non-learned baselines and for analyzing action importance.

Implemented primarily in:

- `experiments/run_experiments.py`

### Baseline Comparison

The learned PPO policy is compared against:

- `Random` policy
- `Static` policy
- `Simple Rule-Based` policy
- `Enhanced Rule-Based` policy

This comparison is intended to show whether the learned sequential policy outperforms weaker and stronger handcrafted alternatives in the simulated environment.

### Action Suppression Analysis

The project also includes an **action suppression analysis**.

In this analysis, one selected action is suppressed and replaced at evaluation time by a fallback action, and the resulting performance drop is measured relative to the full learned policy.

This analysis is more precise to describe as **action suppression analysis** than as full retraining ablation, because separate ablated PPO models are not retrained from scratch.

---

## Telemetry and Logging

The telemetry system records both step-level and episode-level outputs.

### Step-level logging

Saved to:

- `training_step_log.csv`

Includes fields such as:

- episode
- step
- engagement
- motivation
- flow
- performance
- action
- reward
- reward components (when available)

### Episode-level logging

Saved to:

- `training_episode_log.csv`

Includes fields such as:

- episode reward
- episode length
- policy loss
- value loss
- entropy
- total loss
- mean advantage
- mean return
- final learner state

### Summary logging

Saved to:

- `training_summary.json`

This summary provides aggregate statistics over the full training run.

Implemented in:

- `logger/telemetry.py`

---

## Visualization Outputs

The Python pipeline generates several diagnostic visualizations, including:

- reward curve
- loss curves
- entropy curve
- action distribution
- state trajectories
- baseline comparison plots
- action suppression plots
- optional policy heatmaps

These plots are intended to support training inspection, result interpretation, and thesis reporting.

Visualization support is implemented primarily in:

- `logger/telemetry.py`
- `logger/heatmap_generator.py`

---

## Exported Artifacts

After training, the system exports two main artifact types.

### 1. Model Checkpoint

A standard PyTorch checkpoint is exported for reproducibility and possible later reuse.

Typical output:

- `ppo_agent.pt`

Implemented in:

- `export/export_model.py`

Optional TorchScript export may also be produced as an auxiliary artifact.

### 2. Deterministic JSON Policy

The main deployment artifact is:

- `adaptive_policy.json`

Implemented in:

- `export/export_policy_json.py`

This file contains:

- `metadata`
- `policy`

The exported `policy` is a deterministic lookup table keyed by discretized deployment-state keys of the form:

- `eng=0.25|mot=0.50|flow=0.75|perf=1.00`

Each entry contains:

- observable state values
- selected action
- mapped deployment decision
- policy probabilities
- value estimate

This JSON artifact is the primary bridge between the Python training pipeline and the Flutter runtime library.

---

## Deployment Decision Mapping

Training-time actions are translated into deployment-oriented decisions through:

- `export/action_mapper.py`

This mapping preserves the original action semantics while exposing deployment-facing information such as:

- current difficulty
- next difficulty
- difficulty change direction
- support strategy
- human-readable reason
- pedagogical effect

This allows the Flutter runtime to execute adaptive behavior in a deterministic and interpretable way.

---

## API Server

A FastAPI-based server is included for optional external querying of the exported policy.

Implemented in:

- `api/api_server.py`

Example functionality includes:

- health check
- metadata access
- exported policy lookup
- deployment decision retrieval

The API operates over the exported deterministic JSON policy rather than retraining or sampling from the PPO model online.

---

## Running the System

### Main end-to-end run

Use:

- `python main.py`

This orchestrates:

- configuration loading
- training
- logging
- evaluation
- action suppression analysis
- model export
- JSON policy export

### Configuration

Main configuration file:

- `configs/config.yaml`

This file controls:

- PPO training hyperparameters
- reward settings
- environment dynamics
- export parameters
- evaluation settings
- output paths

---

## Project Structure

```text
adaptive_gamification_rl/
├── agent/
│   └── ppo_agent.py
├── api/
│   └── api_server.py
├── configs/
│   └── config.yaml
├── environment/
│   └── learner_env.py
├── experiments/
│   ├── run_ablation_study.py
│   ├── run_baseline_comparison.py
│   └── run_experiments.py
├── export/
│   ├── action_mapper.py
│   ├── export_model.py
│   └── export_policy_json.py
├── logger/
│   ├── heatmap_generator.py
│   └── telemetry.py
├── training/
│   └── train.py
├── utils/
│   └── helpers.py
└── main.py
```

---

## Integration with Flutter

The primary deployment artifact consumed by the Flutter library is:

- `adaptive_policy.json`

The Flutter layer loads this exported policy, maps runtime user telemetry into the same deployment-facing state representation, and performs deterministic policy lookup during quiz or lesson interaction.

The Python module therefore serves as the **training and export side** of the full end-to-end adaptive system, while Flutter serves as the **deployment and execution side**.

---

## Current Research Scope

This module supports the following validated scope:

- simulation-based offline reinforcement learning
- structured evaluation against non-learned baselines
- deterministic exported policy generation
- deployment-oriented JSON policy execution support
- action suppression analysis for learned policy inspection

The current implementation should be understood as a **deployment-oriented research prototype** rather than a claim of full real-world human-subject educational validation.

---

## Research Goal

The goal of this module is to investigate how reinforcement learning can support adaptive educational systems through:

- sequential adaptive decision-making
- learner-state-aware intervention selection
- structured offline training
- deterministic policy export
- reusable downstream deployment

The broader contribution is not merely a trained model, but an end-to-end adaptive pipeline connecting:

- simulation
- reinforcement learning
- evaluation
- export
- and deployment-oriented execution.