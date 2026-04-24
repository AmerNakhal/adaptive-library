/// App-side difficulty labels (string) used across UI and lesson bank.
/// These should match what your RL policy outputs:
/// veryEasy | easy | medium | hard | veryHard
class DifficultyMapper {
  static const List<String> ordered = <String>[
    'veryEasy',
    'easy',
    'medium',
    'hard',
    'veryHard',
  ];

  static int toIndex(String difficulty) {
    final idx = ordered.indexOf(difficulty);
    return idx == -1 ? 0 : idx;
  }

  static String fromIndex(int index) {
    if (index < 0) return ordered.first;
    if (index >= ordered.length) return ordered.last;
    return ordered[index];
  }

  static String clampToKnown(String value) {
    return ordered.contains(value) ? value : ordered.first;
  }
}