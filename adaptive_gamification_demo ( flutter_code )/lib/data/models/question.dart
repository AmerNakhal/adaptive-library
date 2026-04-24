/// Difficulty labels used by lesson questions.
enum DifficultyLevel {
  veryEasy,
  easy,
  medium,
  hard,
  veryHard,
}

/// Converts a string difficulty value into a [DifficultyLevel].
///
/// Unknown values fall back to [DifficultyLevel.easy].
DifficultyLevel difficultyFromString(String value) {
  switch (value) {
    case 'veryEasy':
      return DifficultyLevel.veryEasy;
    case 'easy':
      return DifficultyLevel.easy;
    case 'medium':
      return DifficultyLevel.medium;
    case 'hard':
      return DifficultyLevel.hard;
    case 'veryHard':
      return DifficultyLevel.veryHard;
    default:
      return DifficultyLevel.easy;
  }
}

/// Converts a [DifficultyLevel] to its string representation.
String difficultyToString(DifficultyLevel value) => value.name;

/// Represents a lesson question used by the demo application.
class Question {
  final String id;
  final String lessonId;
  final String prompt;
  final List<String> options;

  /// Zero-based correct option index.
  final int correctIndex;

  final String explanation;
  final DifficultyLevel difficulty;
  final List<String> tags;

  const Question({
    required this.id,
    required this.lessonId,
    required this.prompt,
    required this.options,
    required this.correctIndex,
    required this.explanation,
    required this.difficulty,
    required this.tags,
  });

  /// Whether the provided [selectedIndex] matches the correct answer.
  bool isCorrect(int selectedIndex) => selectedIndex == correctIndex;

  /// Human-readable difficulty label.
  String get difficultyLabel => difficultyToString(difficulty);

  /// Creates a [Question] from JSON.
  ///
  /// Supported key aliases include:
  /// - `question_id`, `questionId`, `id`
  /// - `lesson_id`, `lessonId`
  /// - `correct_index`, `correctIndex`
  factory Question.fromJson(Map<String, dynamic> json) {
    final dynamic optionsValue = json['options'];
    final dynamic tagsValue = json['tags'];
    final dynamic correctIndexValue =
        json['correct_index'] ?? json['correctIndex'];

    return Question(
      id: (json['question_id'] ?? json['questionId'] ?? json['id'] ?? '')
          .toString(),
      lessonId: (json['lesson_id'] ?? json['lessonId'] ?? '').toString(),
      prompt: (json['prompt'] ?? '').toString(),
      options: (optionsValue as List<dynamic>? ?? const <dynamic>[])
          .map((value) => value.toString())
          .toList(growable: false),
      correctIndex: (correctIndexValue is num) ? correctIndexValue.toInt() : 0,
      explanation: (json['explanation'] ?? '').toString(),
      difficulty: difficultyFromString(
        (json['difficulty'] ?? 'easy').toString(),
      ),
      tags: (tagsValue as List<dynamic>? ?? const <dynamic>[])
          .map((value) => value.toString())
          .toList(growable: false),
    );
  }

  /// Returns a copy of this question with selected fields replaced.
  Question copyWith({
    String? id,
    String? lessonId,
    String? prompt,
    List<String>? options,
    int? correctIndex,
    String? explanation,
    DifficultyLevel? difficulty,
    List<String>? tags,
  }) {
    return Question(
      id: id ?? this.id,
      lessonId: lessonId ?? this.lessonId,
      prompt: prompt ?? this.prompt,
      options: options ?? this.options,
      correctIndex: correctIndex ?? this.correctIndex,
      explanation: explanation ?? this.explanation,
      difficulty: difficulty ?? this.difficulty,
      tags: tags ?? this.tags,
    );
  }

  /// Converts this question to JSON.
  Map<String, dynamic> toJson() => {
    'id': id,
    'lessonId': lessonId,
    'prompt': prompt,
    'options': options,
    'correctIndex': correctIndex,
    'explanation': explanation,
    'difficulty': difficultyToString(difficulty),
    'tags': tags,
  };

  @override
  String toString() {
    return 'Question('
        'id=$id, '
        'lessonId=$lessonId, '
        'difficulty=${difficulty.name}, '
        'correctIndex=$correctIndex'
        ')';
  }
}