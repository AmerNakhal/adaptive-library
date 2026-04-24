import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/lesson.dart';

class LocalLessonSource {
  final AssetBundle? bundle;
  final String assetPath;

  LocalLessonSource({
    this.bundle,
    required this.assetPath,
  });

  /// Loads all lessons from the configured local JSON asset.
  ///
  /// Expected JSON shape:
  /// {
  ///   "lessons": [ ... ]
  /// }
  ///
  /// Throws a [FormatException] if the asset does not follow the expected
  /// structure.
  Future<List<Lesson>> loadAllLessons() async {
    final AssetBundle assetBundle = bundle ?? rootBundle;
    final String raw = await assetBundle.loadString(assetPath);
    final dynamic decoded = jsonDecode(raw);

    if (decoded is! Map<String, dynamic>) {
      throw const FormatException(
        'lesson_bank.json must be a JSON object.',
      );
    }

    final dynamic lessonsValue = decoded['lessons'];
    if (lessonsValue is! List<dynamic>) {
      throw const FormatException(
        'lesson_bank.json must contain a "lessons" array.',
      );
    }

    return lessonsValue
        .whereType<Map<dynamic, dynamic>>()
        .map(
          (lessonMap) => Lesson.fromJson(
        Map<String, dynamic>.from(lessonMap),
      ),
    )
        .toList(growable: false);
  }
}