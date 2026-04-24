class AppConstants {
  // ---------------------------------------------------------------------------
  // App metadata
  // ---------------------------------------------------------------------------

  static const String appVersion = '0.1.0-demo';

  // ---------------------------------------------------------------------------
  // Asset paths
  // ---------------------------------------------------------------------------

  static const String policyAssetPath =
      'assets/policies/adaptive_policy.json';

  static const String lessonBankAssetPath =
      'assets/data/lesson_bank.json';

  // ---------------------------------------------------------------------------
  // External links
  // ---------------------------------------------------------------------------

  static const String pubDevUrl =
      'https://pub.dev/packages/adaptive_gamification';

  static const String githubUrl =
      'https://github.com/AmerNakhal/adaptive-gamification-library';

  // ---------------------------------------------------------------------------
  // App defaults
  // ---------------------------------------------------------------------------

  static const int questionsPerSession = 10;
  static const int maxStreakForNormalization = 5;

  // ---------------------------------------------------------------------------
  // Difficulty labels
  // These must match exported policy output strings.
  // ---------------------------------------------------------------------------

  static const String diffVeryEasy = 'veryEasy';
  static const String diffEasy = 'easy';
  static const String diffMedium = 'medium';
  static const String diffHard = 'hard';
  static const String diffVeryHard = 'veryHard';

  static const List<String> difficultyOrder = <String>[
    diffVeryEasy,
    diffEasy,
    diffMedium,
    diffHard,
    diffVeryHard,
  ];
}