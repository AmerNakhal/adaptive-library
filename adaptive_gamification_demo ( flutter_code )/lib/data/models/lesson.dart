import 'question.dart';

/// Represents a lesson track unit used by the demo application.
class Lesson {
  final String id;
  final String track;
  final String title;
  final String summary;
  final int estimatedMinutes;
  final List<String> prerequisites;
  final List<String> tags;
  final List<Question> questions;

  const Lesson({
    required this.id,
    required this.track,
    required this.title,
    required this.summary,
    required this.estimatedMinutes,
    required this.prerequisites,
    required this.tags,
    required this.questions,
  });

  /// Creates a [Lesson] from JSON.
  ///
  /// Supported key aliases include:
  /// - `lesson_id`
  /// - `lessonId`
  /// - `id`
  ///
  /// If a question does not explicitly contain a lesson id, it is injected
  /// from the parent lesson during parsing.
  factory Lesson.fromJson(Map<String, dynamic> json) {
    final String lessonId =
    (json['lesson_id'] ?? json['lessonId'] ?? json['id'] ?? '').toString();

    final dynamic questionsValue = json['questions'];
    final List<dynamic> rawQuestions =
    (questionsValue is List<dynamic>) ? questionsValue : const <dynamic>[];

    final dynamic estimatedMinutesValue =
        json['estimated_minutes'] ?? json['estimatedMinutes'];

    final List<Question> questions = rawQuestions
        .whereType<Map<dynamic, dynamic>>()
        .map((questionMap) {
      final Map<String, dynamic> qMap =
      Map<String, dynamic>.from(questionMap);

      qMap.putIfAbsent('lessonId', () => lessonId);
      qMap.putIfAbsent('lesson_id', () => lessonId);

      return Question.fromJson(qMap);
    })
        .toList(growable: false);

    return Lesson(
      id: lessonId,
      track: (json['track'] ?? '').toString(),
      title: (json['title'] ?? '').toString(),
      summary: (json['summary'] ?? '').toString(),
      estimatedMinutes:
      (estimatedMinutesValue is num) ? estimatedMinutesValue.toInt() : 0,
      prerequisites:
      (json['prerequisites'] as List<dynamic>? ?? const <dynamic>[])
          .map((value) => value.toString())
          .toList(growable: false),
      tags: (json['tags'] as List<dynamic>? ?? const <dynamic>[])
          .map((value) => value.toString())
          .toList(growable: false),
      questions: questions,
    );
  }

  /// Converts this lesson to JSON.
  Map<String, dynamic> toJson() => {
    'lesson_id': id,
    'track': track,
    'title': title,
    'summary': summary,
    'estimated_minutes': estimatedMinutes,
    'prerequisites': prerequisites,
    'tags': tags,
    'questions': questions.map((q) => q.toJson()).toList(growable: false),
  };
}