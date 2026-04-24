import '../../data/models/question.dart';
import '../../data/models/session_log.dart';
import '../../data/models/reward_event.dart';
import '../../data/repositories/session_repository.dart';

class AnswerQuestion {
  final SessionRepository _sessions;

  AnswerQuestion(this._sessions);

  Future<SessionLog> call({
    required SessionLog session,
    required Question question,
    required int selectedIndex,
    required double responseTimeSec,
  }) async {
    final correct = question.isCorrect(selectedIndex);

    final log = AnswerLog(
      questionId: question.id,
      difficulty: question.difficulty,
      selectedIndex: selectedIndex,
      isCorrect: correct,
      responseTimeSec: responseTimeSec,
      at: DateTime.now(),
    );

    final newAnswers = [...session.answers, log];
    final total = session.totalQuestions + 1;
    final correctCount = session.correctAnswers + (correct ? 1 : 0);

    // simple rewards (demo): +10 XP correct, +2 XP wrong
    final rewards = [...session.rewards, RewardEvent.xp(correct ? 10 : 2)];

    final updated = session.copyWith(
      answers: newAnswers,
      totalQuestions: total,
      correctAnswers: correctCount,
      rewards: rewards,
    );

    await _sessions.update(updated);
    return updated;
  }
}