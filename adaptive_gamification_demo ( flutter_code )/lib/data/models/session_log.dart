import 'question.dart';
import 'reward_event.dart';

/// Immutable log entry for a single answered question inside a session.
class AnswerLog {
  final String questionId;
  final DifficultyLevel difficulty;
  final int selectedIndex;
  final bool isCorrect;
  final double responseTimeSec;
  final DateTime at;

  const AnswerLog({
    required this.questionId,
    required this.difficulty,
    required this.selectedIndex,
    required this.isCorrect,
    required this.responseTimeSec,
    required this.at,
  });

  factory AnswerLog.fromJson(Map<String, dynamic> json) {
    return AnswerLog(
      questionId: (json['questionId'] ?? '').toString(),
      difficulty: _difficultyFromString((json['difficulty'] ?? 'veryEasy').toString()),
      selectedIndex: (json['selectedIndex'] as num?)?.toInt() ?? 0,
      isCorrect: json['isCorrect'] == true,
      responseTimeSec: (json['responseTimeSec'] as num?)?.toDouble() ?? 0.0,
      at: DateTime.tryParse((json['at'] ?? '').toString()) ?? DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() => {
    'questionId': questionId,
    'difficulty': difficulty.name,
    'selectedIndex': selectedIndex,
    'isCorrect': isCorrect,
    'responseTimeSec': responseTimeSec,
    'at': at.toIso8601String(),
  };

  static DifficultyLevel _difficultyFromString(String value) {
    switch (value) {
      case 'veryEasy':
        return DifficultyLevel.veryEasy;
      case 'easy':
        return DifficultyLevel.easy;
      case 'medium':
        return DifficultyLevel.medium;
      case 'hard':
        return DifficultyLevel.hard;
      case 'veryHard':
        return DifficultyLevel.veryHard;
      default:
        return DifficultyLevel.veryEasy;
    }
  }
}

/// Immutable session-level log used to persist adaptive interaction history.
class SessionLog {
  final String id;
  final String lessonId;
  final DateTime startedAt;
  final DateTime? endedAt;

  final List<AnswerLog> answers;
  final List<RewardEvent> rewards;

  /// Aggregate fields
  final int totalQuestions;
  final int correctAnswers;
  final int finalDifficultyIndex; // 0..4
  final String? lastDecisionReason;
  final String? lastNextDifficulty; // veryEasy..veryHard

  const SessionLog({
    required this.id,
    required this.lessonId,
    required this.startedAt,
    required this.endedAt,
    required this.answers,
    required this.rewards,
    required this.totalQuestions,
    required this.correctAnswers,
    required this.finalDifficultyIndex,
    required this.lastDecisionReason,
    required this.lastNextDifficulty,
  });

  /// Returns the session accuracy in the range [0.0, 1.0].
  double get accuracy {
    return totalQuestions == 0
        ? 0.0
        : (correctAnswers / totalQuestions).clamp(0.0, 1.0);
  }

  /// Whether the session has been completed.
  bool get isCompleted => endedAt != null;

  /// Returns the session duration if the session has ended.
  Duration? get duration =>
      endedAt == null ? null : endedAt!.difference(startedAt);

  factory SessionLog.newSession({
    required String id,
    required String lessonId,
    required int initialDifficultyIndex,
  }) {
    return SessionLog(
      id: id,
      lessonId: lessonId,
      startedAt: DateTime.now(),
      endedAt: null,
      answers: const <AnswerLog>[],
      rewards: const <RewardEvent>[],
      totalQuestions: 0,
      correctAnswers: 0,
      finalDifficultyIndex: initialDifficultyIndex,
      lastDecisionReason: null,
      lastNextDifficulty: null,
    );
  }

  factory SessionLog.fromJson(Map<String, dynamic> json) {
    final answersJson = (json['answers'] as List?) ?? const [];
    final rewardsJson = (json['rewards'] as List?) ?? const [];

    return SessionLog(
      id: (json['id'] ?? '').toString(),
      lessonId: (json['lessonId'] ?? '').toString(),
      startedAt: DateTime.tryParse((json['startedAt'] ?? '').toString()) ?? DateTime.now(),
      endedAt: json['endedAt'] == null
          ? null
          : DateTime.tryParse(json['endedAt'].toString()),
      answers: answersJson
          .whereType<Map>()
          .map((e) => AnswerLog.fromJson(Map<String, dynamic>.from(e)))
          .toList(growable: false),
      rewards: rewardsJson
          .whereType<Map>()
          .map((e) => RewardEvent.fromJson(Map<String, dynamic>.from(e)))
          .toList(growable: false),
      totalQuestions: (json['totalQuestions'] as num?)?.toInt() ?? 0,
      correctAnswers: (json['correctAnswers'] as num?)?.toInt() ?? 0,
      finalDifficultyIndex: (json['finalDifficultyIndex'] as num?)?.toInt() ?? 0,
      lastDecisionReason: json['lastDecisionReason']?.toString(),
      lastNextDifficulty: json['lastNextDifficulty']?.toString(),
    );
  }

  SessionLog copyWith({
    DateTime? endedAt,
    bool clearEndedAt = false,
    List<AnswerLog>? answers,
    List<RewardEvent>? rewards,
    int? totalQuestions,
    int? correctAnswers,
    int? finalDifficultyIndex,
    String? lastDecisionReason,
    String? lastNextDifficulty,
  }) {
    return SessionLog(
      id: id,
      lessonId: lessonId,
      startedAt: startedAt,
      endedAt: clearEndedAt ? null : (endedAt ?? this.endedAt),
      answers: answers ?? this.answers,
      rewards: rewards ?? this.rewards,
      totalQuestions: totalQuestions ?? this.totalQuestions,
      correctAnswers: correctAnswers ?? this.correctAnswers,
      finalDifficultyIndex: finalDifficultyIndex ?? this.finalDifficultyIndex,
      lastDecisionReason: lastDecisionReason ?? this.lastDecisionReason,
      lastNextDifficulty: lastNextDifficulty ?? this.lastNextDifficulty,
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'lessonId': lessonId,
    'startedAt': startedAt.toIso8601String(),
    'endedAt': endedAt?.toIso8601String(),
    'answers': answers.map((a) => a.toJson()).toList(growable: false),
    'rewards': rewards.map((r) => r.toJson()).toList(growable: false),
    'totalQuestions': totalQuestions,
    'correctAnswers': correctAnswers,
    'finalDifficultyIndex': finalDifficultyIndex,
    'lastDecisionReason': lastDecisionReason,
    'lastNextDifficulty': lastNextDifficulty,
    'accuracy': accuracy,
    'isCompleted': isCompleted,
    'durationSeconds': duration?.inSeconds,
  };
}