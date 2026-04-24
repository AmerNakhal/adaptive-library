/// Tracks the learner's current consecutive-correct-answer streak.
class StreakService {
  int _streak = 0;

  /// Current correct-answer streak.
  int get streak => _streak;

  /// Updates the streak state after an answer is submitted.
  void onAnswer(bool correct) {
    if (correct) {
      _streak += 1;
    } else {
      _streak = 0;
    }
  }

  /// Resets the streak to zero.
  void reset() {
    _streak = 0;
  }
}