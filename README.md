# Adaptive Gamification Library System

A deployment-oriented adaptive gamification system that combines a **Python-based reinforcement learning training and export pipeline**, a **reusable Adaptive Gamification Library for Flutter-based applications**, and a **Flutter demonstration application for integration validation**.

The system trains adaptive policies offline, exports them as structured JSON artifacts, encapsulates them in the `adaptive_gamification` Flutter library, and validates deterministic adaptive policy execution inside a realistic Flutter application flow.

---

## Overview

This repository contains the complete implementation of an end-to-end offline-to-library-to-application adaptive learning pipeline built around **reinforcement learning-driven adaptive difficulty regulation within a broader adaptive gamification formulation**.

The repository is organized into four connected layers:

1. **Python training pipeline** for simulation-based policy learning using PPO.
2. **Policy export layer** for converting the learned policy into a structured JSON artifact.
3. **Adaptive Gamification Library** implemented as the reusable `adaptive_gamification` Flutter package.
4. **Flutter demo application** used as a controlled integration validation environment.

The primary software artifact of this system is the reusable Flutter library, not the demonstration application. The demo application exists to verify that the library can be consumed by a real Flutter application, invoked during adaptive sessions, and used to produce observable adaptive decisions, session logs, and analytics outputs.

---

## Core Idea

Rather than performing reinforcement learning directly inside the deployed Flutter application, this system separates **offline policy learning** from **library-based deployment execution**.

- **Offline training:** a PPO-based reinforcement learning agent is trained in Python using a simulated learner environment.
- **Policy export:** the learned policy is converted into a structured JSON representation.
- **Library packaging and execution:** the exported policy is loaded, validated, and executed deterministically by the reusable `adaptive_gamification` Flutter library.
- **Application-level validation:** a Flutter demo application consumes the library and verifies adaptive behavior through session flow, decision outputs, logs, and analytics views.

This separation improves:

- reproducibility,
- deterministic execution,
- software modularity,
- package-level reuse,
- interpretability,
- deployment feasibility,
- and integration clarity.

---

## Repository Components

### 1. Python Training Pipeline

The Python side of the project is responsible for:

- constructing the simulated learner environment,
- training the PPO-based adaptive agent,
- logging training metrics,
- evaluating convergence and policy behavior,
- comparing policy behavior against baseline strategies,
- running ablation and multi-seed experiments,
- exporting the learned policy as a structured JSON artifact.

Typical responsibilities include:

- learner simulation,
- state transition modeling,
- reward computation,
- PPO actor-critic training,
- checkpointing,
- result generation,
- policy export,
- baseline comparison,
- ablation analysis.

### 2. Policy Export Layer

The export layer transforms the trained policy into a deployment-ready JSON representation that can be consumed outside the original Python environment.

Its role is to preserve:

- policy metadata,
- state ordering,
- state-key formatting,
- action labels,
- decision details,
- probability summaries,
- value estimates when available,
- and deterministic lookup compatibility.

The exported JSON policy is the bridge between offline learning and Flutter-side library execution.

### 3. Adaptive Gamification Library

The reusable Flutter package is implemented as `adaptive_gamification`.

The library is the primary software artifact of the system. It is designed to support deployment-side execution of exported adaptive policies inside Flutter-based applications.

Its responsibilities include:

- loading exported JSON policy artifacts,
- validating policy structure,
- representing deployment-facing adaptive state through `AdaptiveState`,
- adapting application telemetry through reusable state adapters,
- constructing deterministic policy keys,
- executing deterministic adaptive decisions,
- providing fallback behavior when exact lookup keys are unavailable,
- generating adaptive recommendations,
- exposing decision traces and execution traces,
- supporting session tracking,
- producing analytics-oriented runtime outputs,
- exposing a developer-facing Flutter API through `AdaptiveGamificationLibrary`.

The library is not a reinforcement learning training framework, a full learning management system, or a complete end-user educational platform. It is a reusable Adaptive Gamification Library for executing exported adaptive policies inside Flutter application flows.

### 4. Flutter Demo Application

The Flutter demo application is a controlled validation environment that consumes the `adaptive_gamification` library.

It demonstrates:

- lesson selection and lesson-bank usage,
- adaptive question flow,
- telemetry-to-state adaptation,
- deterministic library invocation,
- adaptive difficulty updates,
- recommendation display,
- decision explanation,
- session logging,
- analytics visualization.

The demo shows that the exported adaptive policy is not only valid as a training artifact, but can also be packaged into a reusable library and consumed coherently by a real Flutter application.

---

## Published Flutter Package

The reusable Flutter package is publicly available on pub.dev:

- **Package name:** `adaptive_gamification`
- **Package page:** `https://pub.dev/packages/adaptive_gamification`

This package is the reusable Adaptive Gamification Library produced by the system. It supports exported policy loading, validation, deterministic adaptive decision execution, recommendation generation, tracing, session tracking, and integration within Flutter application flows.

---

## System Architecture

```text
Python PPO Training Pipeline
        |
        v
Simulated Learner Environment + PPO Agent
        |
        v
Structured JSON Policy Export
        |
        v
Reusable Adaptive Gamification Library
        |
        v
Flutter Demo Application as Consumer
        |
        v
Adaptive Decisions, Recommendations, Traces, Session Logs, Analytics
```

---

## Main Features

- **Offline reinforcement learning training** using PPO.
- **Simulation-based learner modeling** for controlled experimentation.
- **Structured JSON policy export** for deployment-side execution.
- **Reusable Adaptive Gamification Library** for Flutter-based applications.
- **Policy loading and validation** through the Flutter library.
- **Deployment-facing adaptive state representation** using `AdaptiveState`.
- **Reusable state adapters** for converting application telemetry into adaptive state.
- **Deterministic adaptive decision execution** from exported policies.
- **Adaptive recommendation generation** for application-facing integration.
- **Decision and execution tracing** for explainability and inspection.
- **Session tracking and analytics-oriented runtime outputs**.
- **Flutter demo application** for controlled integration validation.
- **Clear separation between offline learning and deployed library execution**.

---

## Adaptive Decision Pipeline

During an adaptive session, the system follows this general loop:

1. The user interacts with the Flutter demo application.
2. The app collects runtime telemetry such as:
   - accuracy,
   - response time,
   - streak behavior,
   - completion progress,
   - current difficulty context.
3. Application telemetry is converted into an `AdaptiveState`, either directly or through a state adapter such as `QuizStateAdapter`.
4. The `adaptive_gamification` library constructs a deterministic policy key from the deployment-facing state.
5. The library retrieves the corresponding adaptive decision from the exported policy.
6. The library returns an `AdaptiveDecision` and, when requested, an `AdaptiveRecommendation`, decision trace, execution trace, or analytics-oriented output.
7. The application applies the returned decision to determine the next difficulty level.
8. Session data is logged for inspection and analytics.

---

## Reinforcement Learning Formulation

The project is based on a reinforcement learning formulation in which:

- the **state** represents deployment-facing learner/session signals such as engagement, motivation, flow, and performance,
- the **action space** includes adaptive intervention categories, with adaptive difficulty regulation as the primary deployment-validated mechanism,
- the **reward** balances learning progression, challenge alignment, engagement sustainability, and behavioral stability,
- the **policy** is optimized offline using **Proximal Policy Optimization (PPO)**,
- the **learned policy** is exported into a deterministic JSON artifact for Flutter-side library execution.

Adaptive gamification is the broader conceptual framing. Adaptive difficulty regulation is the primary mechanism validated through the exported policy, the reusable Flutter library, and the demo application.

---

## Technical Stack

### Python Side

- Python
- PyTorch
- PPO actor-critic training pipeline
- simulated learner environment
- JSON policy export pipeline
- CSV/results logging
- baseline comparison
- ablation experiments
- multi-seed evaluation

### Flutter Library Side

- Flutter
- Dart
- reusable `adaptive_gamification` package
- policy loading and validation
- deployment-facing adaptive state modeling
- state adapters
- deterministic policy lookup
- recommendation generation
- decision and execution tracing
- session tracking
- analytics-oriented runtime outputs

### Flutter Demo Application Side

- Flutter application UI
- lesson and question flow
- adaptive session execution
- library invocation
- session logging
- analytics visualization
- integration validation screens

---

## Repository Structure

```text
adaptive-library/
├── adaptive_gamification_demo ( flutter_code )/   # Flutter demo application
├── adaptive_gamification_rl ( python_code )/      # Python RL training and export pipeline
├── flutter_library/                               # Reusable adaptive_gamification Flutter library
├── results/                                       # Outputs, charts, screenshots, logs
└── README.md
```

---

## Workflow

### Step 1: Train the Policy

Run the Python training pipeline to:

- initialize the simulated learner environment,
- train the PPO-based agent,
- log reward curves and performance outputs,
- compare the learned policy with baseline strategies,
- run ablation and reproducibility experiments,
- select and export the final policy.

### Step 2: Export the Policy

After training, export the learned policy into a structured JSON format. This artifact preserves the information needed by the Flutter library for deterministic policy execution.

### Step 3: Load the Policy in the Flutter Library

The `adaptive_gamification` library loads the exported JSON policy from a map, string, asset, or application-provided source depending on the consuming application setup.

### Step 4: Execute Adaptive Decisions

A Flutter application supplies an `AdaptiveState` or telemetry that can be adapted into an `AdaptiveState`. The library then performs deterministic lookup and returns adaptive outputs such as:

- `AdaptiveDecision`,
- `AdaptiveRecommendation`,
- `DecisionTrace`,
- `ExecutionTrace`,
- session-related outputs,
- analytics-oriented runtime outputs.

### Step 5: Validate Integration Behavior

Use the demo application to inspect:

- adaptive difficulty flow,
- decision consistency,
- fallback behavior,
- session outcomes,
- analytics charts,
- traceability and runtime interpretability.

---

## Library API Concept

The current library is centered on the developer-facing facade:

```dart
final library = AdaptiveGamificationLibrary();

library.initializeFromMap(policyMap);

final decision = library.getDecision(
  state: AdaptiveState(
    engagement: 0.5,
    motivation: 0.5,
    flow: 0.5,
    performance: 0.5,
  ),
);

final recommendation = library.getRecommendation(
  state: AdaptiveState(
    engagement: 0.5,
    motivation: 0.5,
    flow: 0.5,
    performance: 0.5,
  ),
  currentDifficultyRank: 2,
);
```

The public API supports library initialization, deterministic decision retrieval, recommendation generation, diagnostics, traces, session tracking, and analytics-oriented outputs.

---

## Deployment Philosophy

This project intentionally does **not** retrain the reinforcement learning model inside the client application.

Instead, it uses:

- **offline training** for policy learning,
- **structured JSON export** for policy portability,
- **reusable Flutter library execution** for deployment,
- **controlled demo application integration** for validation.

This makes the deployed workflow more:

- stable,
- transparent,
- deterministic,
- reproducible,
- modular,
- and practical for Flutter application integration.

---

## Results and Artifacts

Generated outputs in this project may include:

- trained model checkpoints,
- exported JSON policy files,
- reward curves,
- policy visualizations,
- baseline comparison results,
- ablation results,
- multi-seed evaluation outputs,
- Flutter library test evidence,
- package-readiness evidence,
- session logs,
- analytics screenshots,
- demo runtime evidence.

---

## Screenshots

The following screenshots illustrate the user-facing structure of the demonstration application and the evidence produced when the demo consumes the Adaptive Gamification Library.

### Dashboard Screen

![Dashboard Screen](results/demo_screenshots/dashboard_screen.png)

### Adaptive Session Screen

![Adaptive Session Screen](results/demo_screenshots/adaptive_session_screen.png)

### Session Summary Screen

![Session Summary Screen](results/demo_screenshots/session_summary_screen.png)

### Analytics Screen

![Analytics Screen](results/demo_screenshots/analytics_screen.png)

---

## Research Contribution

This repository represents more than a simple demo implementation. It captures a complete offline-to-library-to-application adaptive pipeline that connects:

- reinforcement learning formulation,
- simulation-based experimentation,
- policy export,
- reusable Flutter library implementation,
- deterministic adaptive policy execution,
- recommendation and trace generation,
- session-aware outputs,
- application-level integration validation.

The main software contribution is the reusable `adaptive_gamification` Flutter library. Its role is to make externally trained adaptive policies usable inside Flutter-based applications through a structured, deterministic, and developer-facing package.

The demo application supports this contribution by validating integration behavior. It is not the primary research artifact and should not be interpreted as a production-scale educational platform or broad end-user effectiveness study.

---

## Limitations

This system should be understood within the scope of a deployment-oriented research project:

- policy learning is based on a simulated learner environment,
- adaptive difficulty regulation is the primary deployment-validated mechanism,
- the library is validated through technical correctness, deterministic execution, package readiness, and controlled application-level integration,
- the demo application is a validation consumer rather than a production learning platform,
- broad third-party adoption has not yet been evaluated,
- large-scale production deployment has not yet been demonstrated,
- real end-user learning effectiveness remains outside the current validated scope.

---

## Future Extensions

Possible future directions include:

- richer learner modeling,
- broader adaptive outputs beyond difficulty regulation,
- additional state adapters for more application domains,
- expanded library API usability evaluation,
- multi-application reuse validation,
- human-subject validation,
- continuous or hybrid state/action representations,
- safe online or hybrid adaptation workflows,
- larger-scale platform integration,
- cloud-assisted deployment architectures.

---

## Reproducibility Notes

To improve reproducibility, keep the following artifacts versioned and documented:

- training configuration,
- random seeds,
- exported policy files,
- policy metadata,
- evaluation outputs,
- baseline and ablation results,
- library API version,
- package validation results,
- demo application test setup,
- session logs and analytics evidence.

---

## Citation

If you use or reference this system in academic work, cite the associated thesis or project documentation.

```bibtex
@misc{adaptive_gamification_library_system,
  title={Adaptive Gamification Library System: Offline Reinforcement Learning, Flutter Library Execution, and Application-Level Validation},
  author={Amer Al Nakhal},
  year={2026}
}
```

---

## Author

**Amer Al Nakhal**  
Repository owner and system developer.
