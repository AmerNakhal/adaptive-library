import 'dart:math';

import '../models/lesson.dart';
import '../models/question.dart';
import '../sources/local_lesson_source.dart';

class LessonRepository {
  final LocalLessonSource source;
  final Random _rng;

  List<Lesson>? _cache;

  LessonRepository({
    required this.source,
    Random? rng,
  }) : _rng = rng ?? Random();

  /// Loads all lessons into memory once for faster repeated access.
  Future<void> warmup() async {
    _cache ??= await source.loadAllLessons();
  }

  /// Returns a lesson by id.
  ///
  /// Throws a [StateError] if no matching lesson is found.
  Future<Lesson> getLessonById(String id) async {
    await warmup();
    final List<Lesson> lessons = _cache!;

    return lessons.firstWhere(
          (lesson) => lesson.id == id,
      orElse: () => throw StateError('Lesson not found: $id'),
    );
  }

  /// Picks a question using a preferred difficulty label.
  ///
  /// Selection order:
  /// 1. exact unused question matching the requested difficulty
  /// 2. any unused question from the lesson
  /// 3. any question from the lesson, allowing repeats
  ///
  /// Throws a [StateError] if the lesson has no questions at all.
  Future<Question> pickQuestion({
    required String lessonId,
    required String difficultyLabel,
    Set<String> excludeIds = const <String>{},
  }) async {
    final Lesson lesson = await getLessonById(lessonId);
    final difficulty = difficultyFromString(difficultyLabel);

    final List<Question> exactCandidates = lesson.questions
        .where(
          (question) =>
      question.difficulty == difficulty &&
          !excludeIds.contains(question.id),
    )
        .toList(growable: false);

    if (exactCandidates.isNotEmpty) {
      return exactCandidates[_rng.nextInt(exactCandidates.length)];
    }

    final List<Question> unusedCandidates = lesson.questions
        .where((question) => !excludeIds.contains(question.id))
        .toList(growable: false);

    if (unusedCandidates.isNotEmpty) {
      return unusedCandidates[_rng.nextInt(unusedCandidates.length)];
    }

    if (lesson.questions.isEmpty) {
      throw StateError('Lesson has no questions: $lessonId');
    }

    return lesson.questions[_rng.nextInt(lesson.questions.length)];
  }
}