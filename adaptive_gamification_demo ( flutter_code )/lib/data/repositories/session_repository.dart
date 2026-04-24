import '../models/session_log.dart';

class SessionRepository {
  final List<SessionLog> _sessions = <SessionLog>[];

  SessionLog? _active;

  /// Returns the currently active in-memory session, if any.
  SessionLog? get activeSession => _active;

  /// Whether there is an active session in progress.
  bool get hasActiveSession => _active != null;

  /// Starts a new in-memory session for the demo application.
  Future<void> startSession({
    required String sessionId,
    required String lessonId,
    required int initialDifficultyIndex,
  }) async {
    _active = SessionLog.newSession(
      id: sessionId,
      lessonId: lessonId,
      initialDifficultyIndex: initialDifficultyIndex,
    );
  }

  /// Updates the active session using the latest accumulated answers.
  Future<void> saveIncrementalAnswers(List<AnswerLog> answers) async {
    final SessionLog? current = _active;
    if (current == null) return;

    final int total = answers.length;
    final int correct = answers.where((answer) => answer.isCorrect).length;

    _active = current.copyWith(
      answers: answers,
      totalQuestions: total,
      correctAnswers: correct,
    );
  }

  /// Finalizes the active session and stores it among completed sessions.
  Future<void> endSession({
    required String finalDifficultyLabel,
    required String? lastReason,
    required String? lastNextDifficulty,
  }) async {
    final SessionLog? current = _active;
    if (current == null) return;

    final SessionLog ended = current.copyWith(
      endedAt: DateTime.now(),
      finalDifficultyIndex: _difficultyIndex(finalDifficultyLabel),
      lastDecisionReason: lastReason,
      lastNextDifficulty: lastNextDifficulty,
    );

    _sessions.add(ended);
    _active = null;
  }

  /// Returns all completed sessions as an immutable list.
  Future<List<SessionLog>> getAllSessions() async {
    return List<SessionLog>.unmodifiable(_sessions);
  }

  /// Returns the most recently completed session, if any.
  Future<SessionLog?> getLatest() async {
    if (_sessions.isEmpty) return null;
    return _sessions.last;
  }

  /// Adds a completed session directly.
  ///
  /// Useful for compatibility paths or testing.
  Future<void> add(SessionLog session) async {
    _sessions.add(session);
  }

  /// Updates a session by id.
  ///
  /// If the provided session matches the active session id, the active
  /// in-memory session is also updated.
  Future<void> update(SessionLog session) async {
    final int index = _sessions.indexWhere((item) => item.id == session.id);
    if (index != -1) {
      _sessions[index] = session;
    }

    if (_active?.id == session.id) {
      _active = session;
    }
  }

  /// Retrieves a session by id.
  ///
  /// The active session is checked first, then completed sessions.
  Future<SessionLog?> getById(String id) async {
    if (_active?.id == id) return _active;

    for (final SessionLog session in _sessions) {
      if (session.id == id) {
        return session;
      }
    }
    return null;
  }

  /// Clears all completed sessions and resets the active session.
  Future<void> clear() async {
    _sessions.clear();
    _active = null;
  }

  int _difficultyIndex(String label) {
    switch (label) {
      case 'veryEasy':
        return 0;
      case 'easy':
        return 1;
      case 'medium':
        return 2;
      case 'hard':
        return 3;
      case 'veryHard':
        return 4;
      default:
        return 2;
    }
  }
}