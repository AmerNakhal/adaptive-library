import 'package:adaptive_gamification/adaptive_gamification.dart';

import '../../core/config/constants.dart';
import '../services/streak_service.dart';
import '../services/telemetry_service.dart';

/// Builds the deployment-facing [AdaptiveState] consumed by the
/// adaptive_gamification Flutter library.
///
/// This use case keeps application telemetry outside the library and delegates
/// telemetry-to-state conversion to [QuizStateAdapter]. This demonstrates that
/// the demo application consumes the reusable library API instead of embedding
/// adaptive-state construction logic directly in the UI layer.
///
/// The resulting [AdaptiveState] contains the four deployment-facing dimensions:
/// - engagement
/// - motivation
/// - flow
/// - performance
class ComputeUserState {
  /// Creates a use case for computing deployment-facing adaptive state.
  ComputeUserState({
    required this.telemetry,
    required this.streak,
    QuizStateAdapter? adapter,
  }) : adapter = adapter ??
      QuizStateAdapter(
        maxResponseTime: 60.0,
        maxStreak: AppConstants.maxStreakForNormalization.toDouble(),
      );

  /// Application telemetry service used to read accuracy and answer counts.
  final TelemetryService telemetry;

  /// Streak service used to read the current correct-answer streak.
  final StreakService streak;

  /// Library-provided adapter used to convert quiz telemetry into [AdaptiveState].
  final QuizStateAdapter adapter;

  /// Creates a normalized [AdaptiveState] from current application signals.
  ///
  /// [currentDifficultyIndex] is passed as an application-side contextual signal
  /// for compatibility with the demo flow. The current [QuizStateAdapter]
  /// primarily uses accuracy, response time, streak, and completion, while this
  /// value remains available for future adapter extensions.
  ///
  /// [lastResponseTimeSec] represents the learner's most recent response time.
  AdaptiveState call({
    required int currentDifficultyIndex,
    required double lastResponseTimeSec,
  }) {
    final answered = telemetry.totalAnswered;

    final completion = answered <= 0
        ? 0.0
        : (answered / AppConstants.questionsPerSession).clamp(0.0, 1.0);

    return adapter.adapt(
      <String, dynamic>{
        'accuracy': telemetry.accuracy,
        'responseTime': lastResponseTimeSec,
        'streak': streak.streak,
        'completion': completion,
        'currentDifficultyIndex': currentDifficultyIndex,
      },
    );
  }
}