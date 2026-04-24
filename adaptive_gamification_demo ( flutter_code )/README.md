# Adaptive Gamification Demo

A Flutter-based demonstration application for validating a reinforcement learning-driven adaptive learning workflow using the `adaptive_gamification` library.

This project serves as the **application-level deployment and validation layer** of a broader adaptive learning system. An adaptive policy is trained offline in Python, exported as a JSON artifact, and then executed at runtime inside Flutter to support adaptive difficulty decisions, structured lesson progression, session logging, and analytics-based feedback.

---

## Overview

This demo is part of a larger end-to-end adaptive learning pipeline built around three main components:

1. **Offline reinforcement learning training pipeline**
   - trains an adaptive policy externally
   - evaluates learning behavior in simulation
   - exports the learned policy as a deployment-ready JSON artifact

2. **Reusable Flutter library**
   - loads the exported policy
   - maps runtime learner telemetry into the policy state representation
   - returns adaptive decisions deterministically

3. **Flutter demo application**
   - presents structured lesson content
   - runs adaptive learning sessions
   - logs runtime decisions and user performance
   - visualizes session outcomes and analytics

This repository contains the **demo application layer**.

---

## Core Purpose

The purpose of this demo is not to train reinforcement learning models inside Flutter. Instead, it demonstrates how an **offline-trained adaptive policy** can be deployed and executed inside a cross-platform educational application.

It validates that the broader system can operate end to end:

- policy training in Python
- policy export as JSON
- policy loading in Flutter
- runtime learner-state construction
- adaptive decision execution
- session logging and analytics visualization

---

## Main Features

- Structured lesson-based learning flow
- Adaptive question difficulty progression
- Runtime policy-driven decision loop
- Deterministic policy execution through exported JSON
- Integration with the `adaptive_gamification` Flutter library
- Session logging for runtime traceability
- Session summary reporting
- Analytics visualization across completed sessions
- Modular Flutter project structure for presentation, data, and integration layers

---

## System Workflow

During an adaptive learning session, the runtime loop proceeds as follows:

1. The application presents a question from the selected lesson track.
2. The learner answers the question.
3. The app updates observable runtime telemetry such as correctness, response time, streak, and difficulty context.
4. A runtime learner state is constructed.
5. The adaptive engine evaluates that state using the exported policy.
6. The system returns the next adaptive decision.
7. The application applies the next recommended difficulty.
8. Session outcomes are logged for later inspection and analytics.

This allows the demo to exhibit adaptive behavior without performing reinforcement learning training inside the client application.

---

## Adaptive Policy Execution

The demo does **not** train a reinforcement learning model at runtime.

Instead, it uses a deployment-oriented execution workflow:

- the adaptive policy is trained offline
- the learned behavior is exported as a structured JSON policy representation
- the Flutter layer loads this exported policy at startup
- runtime decisions are produced through deterministic policy lookup

This design improves:

- reproducibility
- runtime stability
- deployment efficiency
- interpretability of adaptive behavior

---

## Application Structure

The demo uses a layered structure inside `lib/`:

```text
lib/
├── core/
│   ├── config/
│   ├── routing/
│   └── theme/
├── data/
│   ├── models/
│   ├── repositories/
│   └── sources/
├── integration/
│   └── adaptive/
├── presentation/
│   ├── screens/
│   └── state/
├── app.dart
└── main.dart
```

Assets are organized under:

```text
assets/
├── data/
└── policies/
```

This separation helps keep adaptive logic, runtime integration, presentation, and data handling modular and easier to maintain.

---

## Main Screens

The demo application includes a complete interactive flow, including:

- **Splash screen**
- **Onboarding screen**
- **Home dashboard**
- **Learning path selection**
- **Lesson overview screen**
- **Adaptive session screen**
- **Session summary screen**
- **Analytics screen**
- **Settings screen**
- **About screen**

Together, these screens demonstrate how the exported adaptive policy is integrated into a realistic application workflow.

---

## Requirements

- Flutter SDK
- Dart SDK
- Android Studio, VS Code, or another Flutter-compatible IDE
- A valid exported policy file in the expected assets path
- Lesson/content files required by the demo

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/AmerNakhal/adaptive-library.git
cd adaptive-library
```

### 2. Navigate to the demo project

```bash
cd "adaptive_gamification_demo ( flutter_code )"
```

### 3. Install dependencies

```bash
flutter pub get
```

### 4. Run the application

```bash
flutter run
```

---

## Runtime Assets

The project expects runtime assets under the `assets/` directory, including content and policy-related resources.

Typical asset groups include:

- `assets/data/`
- `assets/policies/`

Typical runtime artifacts include:

- lesson/content JSON files
- exported adaptive policy JSON files

Make sure these assets are correctly declared in `pubspec.yaml` before running the application.

---

## Integration with the Flutter Library

This demo is designed to work directly with the `adaptive_gamification` library.

The integration flow is:

- the demo initializes the adaptive engine
- the engine loads the exported adaptive policy
- runtime learner telemetry is mapped into the policy state representation
- the engine returns an `AdaptiveDecision`
- the demo app applies the returned difficulty recommendation and logs the result

This means the demo acts as the **application-level execution layer**, while the library acts as the **reusable adaptive runtime layer**.

---

## Use Case

This demo is intended to validate and illustrate:

- policy export from offline reinforcement learning
- reusable Flutter-based policy execution
- adaptive question sequencing
- runtime learner-state handling
- session logging and analytics for adaptive behavior

It is especially useful for:

- research demonstrations
- thesis or project validation
- educational adaptive-system prototyping
- showcasing deployable adaptive software design in Flutter

---

## What This Demo Is Not

This application is **not**:

- a runtime reinforcement learning trainer
- a production-scale LMS
- a cloud-based adaptive platform
- a full commercial educational product

It is a **research-oriented, deployment-focused demonstration application** designed to validate an adaptive execution pipeline in a realistic Flutter setting.

---

## Design Goals

The project emphasizes:

- modularity
- deterministic execution
- clean adaptive integration
- lightweight deployment
- cross-platform compatibility
- traceable runtime behavior
- interpretable adaptive decisions

---

## Possible Future Extensions

Potential future improvements include:

- broader content domains beyond the current lesson setup
- richer adaptive outputs beyond difficulty regulation
- expanded analytics dashboards
- cloud synchronization and remote storage
- online telemetry aggregation
- safe continual adaptation workflows
- configurable instructor-facing controls

---

## Research Context

This demo application supports a broader reinforcement learning-driven adaptive learning framework in which:

- adaptation is modeled as a sequential decision-making problem
- learner behavior is represented through structured runtime signals
- policy learning is performed offline
- runtime execution is handled by a reusable Flutter library
- deployment validation is performed through an interactive demo application

Accordingly, the demo should be understood as the **deployment validation layer** of the broader research system rather than as a standalone learning platform.

---

## License

Add your preferred license here.

Example:

```text
MIT License
```

---

## Author

**Amer Al Nakhal**

Master’s research project on reinforcement learning-driven adaptive learning systems, exported policy execution, and deployable Flutter-based adaptive software.

# Adaptive Gamification Library Demo

A Flutter demonstration application for validating integration of the reusable `adaptive_gamification` Flutter library in application-level learning scenarios.

This application is not the primary software artifact. The primary artifact is the reusable **AdaptiveGamificationLibrary** provided by the `adaptive_gamification` package. This demo shows how a host Flutter application can load an exported adaptive policy, convert learning telemetry into `AdaptiveState`, execute adaptive decisions through the library, and display decision-related outputs inside an interactive learning flow.

---

## Overview

This demo belongs to a broader adaptive learning pipeline built around three components:

1. **Offline reinforcement learning training pipeline**
   - trains an adaptive policy externally
   - evaluates policy behavior outside the Flutter application
   - exports the learned policy as a structured JSON artifact

2. **Reusable Flutter library**
   - exposes `AdaptiveGamificationLibrary` as the main application-facing API
   - loads and validates exported policy artifacts
   - converts application telemetry into deployment-facing adaptive state through library adapters
   - executes deterministic adaptive decisions
   - supports recommendations, traces, session tracking, and analytics-oriented outputs

3. **Flutter demo application**
   - provides a realistic host-application scenario
   - presents structured lesson content
   - runs adaptive learning sessions
   - applies the adaptive decisions returned by the library
   - records and visualizes session outcomes

This repository contains the **demo application layer** used to validate library integration.

---

## Core Purpose

The purpose of this demo is to validate how the `adaptive_gamification` library can be integrated into a Flutter-based learning application.

The demo does not train reinforcement learning models inside Flutter. Instead, it demonstrates the application-side use of an externally trained and exported adaptive policy through the reusable library API.

The validation focus is on:

- loading an exported policy asset
- initializing `AdaptiveGamificationLibrary`
- adapting observable learning telemetry into `AdaptiveState`
- executing deterministic adaptive decisions
- displaying recommendation-related decision outputs
- recording session-level outcomes
- showing that the application consumes the library rather than embedding adaptive policy logic directly inside the UI

---

## Main Features

- Structured lesson-based learning flow
- Adaptive question difficulty progression
- Integration with the reusable `adaptive_gamification` Flutter library
- Policy loading from exported JSON assets
- Telemetry-to-state adaptation through library-provided adapters
- Deterministic adaptive decision execution through `AdaptiveGamificationLibrary`
- Display of next difficulty, decision reason, support strategy, source action, decision type, and lookup status
- Session logging for runtime traceability
- Session summary reporting
- Analytics visualization across completed sessions
- Modular Flutter structure separating presentation, data, and adaptive-library integration layers

---

## Role of the Demo Application

The demo is an **integration validation application**. It is not the main contribution by itself.

Its role is to demonstrate that a separate Flutter application can consume the reusable library and use it to support adaptive behavior in a realistic learning flow.

In this project framing:

- the reusable library is the primary software artifact
- the exported JSON policy is the deployment artifact produced by the external training pipeline
- this application validates that the library can be integrated and executed inside a Flutter-based host application

---

## System Workflow

During an adaptive learning session, the application-level workflow proceeds as follows:

1. The application presents a question from the selected lesson track.
2. The learner answers the question.
3. The application updates observable telemetry such as correctness, response time, streak, and completion.
4. The demo converts this telemetry into `AdaptiveState`, using the library integration layer and library-provided state adapters.
5. `AdaptiveGamificationLibrary` executes the exported policy deterministically.
6. The library returns an adaptive decision and recommendation-related outputs.
7. The application applies the returned next difficulty to the session flow.
8. Session outcomes are logged for later inspection and analytics.

This allows the demo to exhibit adaptive behavior without performing reinforcement learning training inside the client application.

---

## Adaptive Library Integration

The demo is designed to work directly with the public API of the `adaptive_gamification` library.

The integration flow is:

- the demo initializes `AdaptiveGamificationLibrary`
- the library loads the exported adaptive policy
- application telemetry is converted into `AdaptiveState`
- the library returns an `AdaptiveDecision`
- the demo displays selected decision and recommendation-related outputs
- the demo logs the applied decision and session outcome

This means the demo acts as a **host application and integration validation layer**, while the `adaptive_gamification` package acts as the **reusable Adaptive Gamification Library**.

---

## Adaptive Policy Execution

The demo does **not** train a reinforcement learning model at runtime.

Instead, it uses a deployment-oriented execution workflow:

- the adaptive policy is trained offline
- the learned behavior is exported as a structured JSON policy artifact
- the Flutter application loads this exported policy through the library
- runtime decisions are produced through deterministic library execution

This design supports:

- reproducibility
- runtime stability
- deployment efficiency
- traceability of adaptive behavior
- clearer separation between policy learning and application-side execution

---

## Application Structure

The demo uses a layered structure inside `lib/`:

```text
lib/
├── core/
│   ├── config/
│   ├── routing/
│   └── theme/
├── data/
│   ├── models/
│   ├── repositories/
│   └── sources/
├── integration/
│   └── adaptive/
├── presentation/
│   ├── screens/
│   └── state/
├── app.dart
└── main.dart
```

Assets are organized under:

```text
assets/
├── data/
└── policies/
```

This separation helps keep UI code, content handling, data persistence, and adaptive-library integration modular and easier to maintain.

---

## Main Screens

The demo application includes an interactive learning flow with:

- **Splash screen**
- **Onboarding screen**
- **Home dashboard**
- **Learning path selection**
- **Lesson overview screen**
- **Adaptive session screen**
- **Session summary screen**
- **Analytics screen**
- **Settings screen**
- **About screen**

Together, these screens demonstrate how a host Flutter application can integrate the exported-policy execution capabilities of the reusable library.

---

## Requirements

- Flutter SDK
- Dart SDK
- Android Studio, VS Code, or another Flutter-compatible IDE
- A valid exported policy file in the expected assets path
- Lesson/content files required by the demo

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/AmerNakhal/adaptive-library.git
cd adaptive-library
```

### 2. Navigate to the demo project

```bash
cd "adaptive_gamification_demo ( flutter_code )"
```

### 3. Install dependencies

```bash
flutter pub get
```

### 4. Run the application

```bash
flutter run
```

---

## Runtime Assets

The project expects runtime assets under the `assets/` directory, including lesson content and policy-related resources.

Typical asset groups include:

- `assets/data/`
- `assets/policies/`

Typical runtime artifacts include:

- lesson/content JSON files
- exported adaptive policy JSON files

Make sure these assets are correctly declared in `pubspec.yaml` before running the application.

---

## Relationship to the Flutter Library

The demo depends on the public `adaptive_gamification` library API, including:

- `AdaptiveGamificationLibrary`
- `AdaptiveState`
- `QuizStateAdapter`
- `AdaptiveDecision`
- `AdaptiveRecommendation`
- decision and execution trace-related outputs where exposed through the integration layer

The application does not implement the adaptive policy logic itself. Instead, it consumes the reusable library and applies the returned adaptive outputs to the learning session UI.

---

## Use Case

This demo is intended to validate and illustrate:

- policy export from an offline reinforcement learning pipeline
- reusable Flutter-based adaptive policy integration
- application-side adaptive difficulty updates
- telemetry-to-state conversion through the library integration layer
- session logging and analytics for adaptive behavior
- feasibility of embedding the reusable library inside a Flutter application flow

It is especially useful for:

- research demonstrations
- thesis or project validation
- integration validation of the reusable library
- showing deployable adaptive software design in Flutter

---

## What This Demo Is Not

This application is **not**:

- a runtime reinforcement learning trainer
- the primary reusable library artifact
- a production-scale LMS
- a cloud-based adaptive platform
- a full commercial educational product
- an end-user effectiveness study

It is a research-oriented integration demo designed to validate how the reusable Adaptive Gamification Library can be used inside a realistic Flutter application scenario.

---

## Design Goals

The demo emphasizes:

- modularity
- deterministic execution
- clear adaptive-library integration
- lightweight deployment
- cross-platform compatibility
- traceable runtime behavior
- interpretable adaptive decision outputs
- separation between reusable library logic and host-application UI logic

---

## Possible Future Extensions

Potential future improvements include:

- broader content domains beyond the current lesson setup
- richer adaptive outputs beyond difficulty regulation
- expanded analytics dashboards
- cloud synchronization and remote storage
- online telemetry aggregation
- additional validation scenarios using the same reusable library
- configurable instructor-facing controls

---

## Research Context

This demo application supports a broader reinforcement learning-driven adaptive learning framework in which:

- adaptation is modeled as a sequential decision-making problem
- policy learning is performed offline
- the learned policy is exported as a structured artifact
- runtime execution is handled by a reusable Flutter library
- deployment/integration validation is performed through this interactive demo application

Accordingly, the demo should be understood as the **application-level integration validation layer** of the broader research system. The primary software contribution is the reusable `adaptive_gamification` Flutter library.

---

## License

Add your preferred license here.

Example:

```text
MIT License
```

---

## Author

**Amer Al Nakhal**

Master’s research project on reinforcement learning-driven adaptive learning systems, exported policy execution, reusable Flutter library design, and deployable adaptive software.