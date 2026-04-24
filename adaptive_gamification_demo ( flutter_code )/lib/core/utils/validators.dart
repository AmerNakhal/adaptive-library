class Validators {
  static String? nonEmpty(String? value, {String message = 'Required'}) {
    if (value == null) return message;
    if (value.trim().isEmpty) return message;
    return null;
  }

  static String? inRangeDouble(
      double? value, {
        required double min,
        required double max,
        String message = 'Out of range',
      }) {
    if (value == null) return message;
    if (value < min || value > max) return message;
    return null;
  }

  static String? email(String? value, {String message = 'Invalid email'}) {
    if (value == null || value.trim().isEmpty) return message;
    final v = value.trim();
    final re = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');
    return re.hasMatch(v) ? null : message;
  }
}