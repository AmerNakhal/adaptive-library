import '../config/constants.dart';

class Formatting {
  static String percent(double v, {int decimals = 0}) {
    final p = (v * 100).clamp(0, 100);
    return '${p.toStringAsFixed(decimals)}%';
  }

  static String fixed(double v, {int decimals = 2}) {
    return v.toStringAsFixed(decimals);
  }

  static String difficultyLabel(String diff) {
    switch (diff) {
      case AppConstants.diffVeryEasy:
        return 'Very Easy';
      case AppConstants.diffEasy:
        return 'Easy';
      case AppConstants.diffMedium:
        return 'Medium';
      case AppConstants.diffHard:
        return 'Hard';
      case AppConstants.diffVeryHard:
        return 'Very Hard';
      default:
        return diff;
    }
  }

  static String compactReason(String reason) {
    final r = reason.trim();
    if (r.isEmpty) return '—';
    // keep it short for UI cards
    return r.length > 90 ? '${r.substring(0, 90)}…' : r;
  }
}