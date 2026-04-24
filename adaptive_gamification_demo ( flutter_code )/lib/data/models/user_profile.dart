class UserProfile {
  final String id;
  final String displayName;

  /// rolling stats
  final int totalAnswered;
  final int totalCorrect;

  /// last known
  final int currentDifficultyIndex; // 0..4 maps veryEasy..veryHard
  final int currentStreak;

  const UserProfile({
    required this.id,
    required this.displayName,
    required this.totalAnswered,
    required this.totalCorrect,
    required this.currentDifficultyIndex,
    required this.currentStreak,
  });

  double get accuracy =>
      totalAnswered == 0 ? 0.0 : (totalCorrect / totalAnswered).clamp(0.0, 1.0);

  UserProfile copyWith({
    int? totalAnswered,
    int? totalCorrect,
    int? currentDifficultyIndex,
    int? currentStreak,
  }) {
    return UserProfile(
      id: id,
      displayName: displayName,
      totalAnswered: totalAnswered ?? this.totalAnswered,
      totalCorrect: totalCorrect ?? this.totalCorrect,
      currentDifficultyIndex: currentDifficultyIndex ?? this.currentDifficultyIndex,
      currentStreak: currentStreak ?? this.currentStreak,
    );
  }

  factory UserProfile.initial({
    required String id,
    required String displayName,
  }) {
    return UserProfile(
      id: id,
      displayName: displayName,
      totalAnswered: 0,
      totalCorrect: 0,
      currentDifficultyIndex: 0,
      currentStreak: 0,
    );
  }

  factory UserProfile.fromJson(Map<String, dynamic> json) => UserProfile(
    id: (json['id'] ?? '').toString(),
    displayName: (json['displayName'] ?? '').toString(),
    totalAnswered: (json['totalAnswered'] as num?)?.toInt() ?? 0,
    totalCorrect: (json['totalCorrect'] as num?)?.toInt() ?? 0,
    currentDifficultyIndex: (json['currentDifficultyIndex'] as num?)?.toInt() ?? 0,
    currentStreak: (json['currentStreak'] as num?)?.toInt() ?? 0,
  );

  Map<String, dynamic> toJson() => {
    'id': id,
    'displayName': displayName,
    'totalAnswered': totalAnswered,
    'totalCorrect': totalCorrect,
    'currentDifficultyIndex': currentDifficultyIndex,
    'currentStreak': currentStreak,
  };
}