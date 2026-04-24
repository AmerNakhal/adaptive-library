import '../../data/models/reward_event.dart';
import '../../data/models/session_log.dart';
import '../../data/repositories/session_repository.dart';

class GrantRewards {
  final SessionRepository _sessions;

  GrantRewards(this._sessions);

  Future<SessionLog> call({
    required SessionLog session,
    required List<RewardEvent> rewards,
  }) async {
    final updated = session.copyWith(rewards: [...session.rewards, ...rewards]);
    await _sessions.update(updated);
    return updated;
  }
}