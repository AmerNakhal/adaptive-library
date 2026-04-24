class TimeUtils {
  static DateTime now() => DateTime.now();

  static int msBetween(DateTime a, DateTime b) {
    return b.difference(a).inMilliseconds.abs();
  }

  static double secondsBetween(DateTime a, DateTime b) {
    return (b.difference(a).inMilliseconds.abs() / 1000.0);
  }

  static String formatDuration(Duration d) {
    final m = d.inMinutes;
    final s = d.inSeconds % 60;
    if (m <= 0) return '${s}s';
    return '${m}m ${s}s';
  }
}