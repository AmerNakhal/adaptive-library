enum RewardType {
  xp,
  badge,
  streak,
}

class RewardEvent {
  final RewardType type;
  final int amount;
  final String label;
  final DateTime at;

  const RewardEvent({
    required this.type,
    required this.amount,
    required this.label,
    required this.at,
  });

  factory RewardEvent.xp(int amount) {
    return RewardEvent(
      type: RewardType.xp,
      amount: amount,
      label: 'XP',
      at: DateTime.now(),
    );
  }

  factory RewardEvent.streak(int streak) {
    return RewardEvent(
      type: RewardType.streak,
      amount: streak,
      label: 'Streak',
      at: DateTime.now(),
    );
  }

  factory RewardEvent.badge(String label) {
    return RewardEvent(
      type: RewardType.badge,
      amount: 1,
      label: label,
      at: DateTime.now(),
    );
  }

  factory RewardEvent.fromJson(Map<String, dynamic> json) {
    return RewardEvent(
      type: _rewardTypeFromString((json['type'] ?? 'xp').toString()),
      amount: (json['amount'] as num?)?.toInt() ?? 0,
      label: (json['label'] ?? '').toString(),
      at: DateTime.tryParse((json['at'] ?? '').toString()) ?? DateTime.now(),
    );
  }

  Map<String, dynamic> toJson() => {
    'type': type.name,
    'amount': amount,
    'label': label,
    'at': at.toIso8601String(),
  };

  static RewardType _rewardTypeFromString(String value) {
    switch (value) {
      case 'xp':
        return RewardType.xp;
      case 'badge':
        return RewardType.badge;
      case 'streak':
        return RewardType.streak;
      default:
        return RewardType.xp;
    }
  }
}