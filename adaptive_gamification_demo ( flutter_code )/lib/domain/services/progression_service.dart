import '../../integration/adaptive/difficulty_mapper.dart';

/// Application-side helper for converting adaptive difficulty outputs into
/// app-friendly progression values.
class ProgressionService {
  /// Converts a policy difficulty label into the app's integer index.
  ///
  /// Supported canonical values:
  /// - veryEasy
  /// - easy
  /// - medium
  /// - hard
  /// - veryHard
  int difficultyNameToIndex(String name) {
    return DifficultyMapper.toIndex(name);
  }

  /// Converts an index into the app's canonical difficulty label.
  String difficultyIndexToName(int index) {
    return DifficultyMapper.fromIndex(index);
  }

  /// Clamps a difficulty label to a known app-supported value.
  String clampDifficultyName(String name) {
    return DifficultyMapper.clampToKnown(name);
  }
}