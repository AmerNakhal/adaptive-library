import 'dart:math';
import '../../data/models/session_log.dart';
import '../../data/repositories/session_repository.dart';

class StartSession {
  final SessionRepository _sessions;

  StartSession(this._sessions);

  Future<SessionLog> call({
    required String lessonId,
    required int initialDifficultyIndex,
  }) async {
    final id = _randomId();
    final session = SessionLog.newSession(
      id: id,
      lessonId: lessonId,
      initialDifficultyIndex: initialDifficultyIndex,
    );
    await _sessions.add(session);
    return session;
  }

  String _randomId() {
    final r = Random();
    return DateTime.now().millisecondsSinceEpoch.toString() +
        '_' +
        r.nextInt(1 << 32).toString();
  }
}