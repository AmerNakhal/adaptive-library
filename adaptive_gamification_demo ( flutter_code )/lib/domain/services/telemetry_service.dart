import '../../data/models/session_log.dart';

/// Tracks session-level learner telemetry used by adaptive decision logic.
///
/// Responsibilities:
/// - tracking total answered questions
/// - tracking total correct answers
/// - maintaining running average response time
/// - exposing derived accuracy
class TelemetryService {
  int _totalAnswered = 0;
  int _totalCorrect = 0;
  double _avgResponseTime = 0.0;

  /// Total number of answered questions in the current session.
  int get totalAnswered => _totalAnswered;

  /// Total number of correctly answered questions in the current session.
  int get totalCorrect => _totalCorrect;

  /// Running average response time in seconds.
  double get avgResponseTime => _avgResponseTime;

  /// Session accuracy in the range `[0.0, 1.0]`.
  double get accuracy =>
      _totalAnswered == 0 ? 0.0 : (_totalCorrect / _totalAnswered).clamp(0.0, 1.0);

  /// Adds a new answer log and updates telemetry aggregates.
  void addAnswer(AnswerLog log) {
    _totalAnswered += 1;
    if (log.isCorrect) {
      _totalCorrect += 1;
    }

    // Online mean update.
    _avgResponseTime = _avgResponseTime +
        ((log.responseTimeSec - _avgResponseTime) / _totalAnswered);
  }

  /// Clears all accumulated telemetry.
  void reset() {
    _totalAnswered = 0;
    _totalCorrect = 0;
    _avgResponseTime = 0.0;
  }
}