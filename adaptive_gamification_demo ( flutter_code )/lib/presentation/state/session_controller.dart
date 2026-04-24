import 'dart:math';

import 'package:adaptive_gamification/adaptive_gamification.dart';
import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../data/models/lesson.dart';
import '../../data/models/question.dart';
import '../../data/models/session_log.dart';
import '../../data/repositories/lesson_repository.dart';
import '../../data/repositories/session_repository.dart';
import '../../domain/usecases/compute_user_state.dart';
import '../../domain/usecases/decide_next_difficulty.dart';
import '../../integration/adaptive/difficulty_mapper.dart';

enum SessionStatus { idle, loading, inProgress, finished, error }

class SessionState extends Equatable {
  final SessionStatus status;

  final Lesson? lesson;
  final Question? question;
  final int questionIndex;

  /// currentDifficulty label: veryEasy/easy/medium/hard/veryHard
  final String currentDifficulty;

  /// last adaptive decision summary
  final String? lastNextDifficulty;
  final String? lastReason;
  final String? lastSupportStrategy;
  final String? lastSourceActionName;
  final String? lastDecisionType;
  final bool? lastFoundExactMatch;

  /// telemetry
  final int totalAnswered;
  final int correctAnswered;
  final int correctStreak;
  final double lastResponseTimeSec;

  /// session log
  final List<AnswerLog> answers;

  /// current session object id (for repository updates)
  final String? sessionId;

  final String? errorMessage;

  const SessionState({
    this.status = SessionStatus.idle,
    this.lesson,
    this.question,
    this.questionIndex = 0,
    this.currentDifficulty = 'veryEasy',
    this.lastNextDifficulty,
    this.lastReason,
    this.lastSupportStrategy,
    this.lastSourceActionName,
    this.lastDecisionType,
    this.lastFoundExactMatch,
    this.totalAnswered = 0,
    this.correctAnswered = 0,
    this.correctStreak = 0,
    this.lastResponseTimeSec = 0,
    this.answers = const [],
    this.sessionId,
    this.errorMessage,
  });

  SessionState copyWith({
    SessionStatus? status,
    Lesson? lesson,
    Question? question,
    int? questionIndex,
    String? currentDifficulty,
    String? lastNextDifficulty,
    String? lastReason,
    String? lastSupportStrategy,
    String? lastSourceActionName,
    String? lastDecisionType,
    bool? lastFoundExactMatch,
    int? totalAnswered,
    int? correctAnswered,
    int? correctStreak,
    double? lastResponseTimeSec,
    List<AnswerLog>? answers,
    String? sessionId,
    String? errorMessage,
  }) {
    return SessionState(
      status: status ?? this.status,
      lesson: lesson ?? this.lesson,
      question: question ?? this.question,
      questionIndex: questionIndex ?? this.questionIndex,
      currentDifficulty: currentDifficulty ?? this.currentDifficulty,
      lastNextDifficulty: lastNextDifficulty ?? this.lastNextDifficulty,
      lastReason: lastReason ?? this.lastReason,
      lastSupportStrategy: lastSupportStrategy ?? this.lastSupportStrategy,
      lastSourceActionName: lastSourceActionName ?? this.lastSourceActionName,
      lastDecisionType: lastDecisionType ?? this.lastDecisionType,
      lastFoundExactMatch: lastFoundExactMatch ?? this.lastFoundExactMatch,
      totalAnswered: totalAnswered ?? this.totalAnswered,
      correctAnswered: correctAnswered ?? this.correctAnswered,
      correctStreak: correctStreak ?? this.correctStreak,
      lastResponseTimeSec: lastResponseTimeSec ?? this.lastResponseTimeSec,
      answers: answers ?? this.answers,
      sessionId: sessionId ?? this.sessionId,
      errorMessage: errorMessage,
    );
  }

  @override
  List<Object?> get props => [
    status,
    lesson,
    question,
    questionIndex,
    currentDifficulty,
    lastNextDifficulty,
    lastReason,
    lastSupportStrategy,
    lastSourceActionName,
    lastDecisionType,
    lastFoundExactMatch,
    totalAnswered,
    correctAnswered,
    correctStreak,
    lastResponseTimeSec,
    answers,
    sessionId,
    errorMessage,
  ];
}

class SessionCubit extends Cubit<SessionState> {
  final LessonRepository lessonRepository;
  final SessionRepository sessionRepository;
  final ComputeUserState computeUserState;
  final DecideNextDifficulty decideNextDifficulty;

  DateTime? _questionStart;

  SessionCubit({
    required this.lessonRepository,
    required this.sessionRepository,
    required this.computeUserState,
    required this.decideNextDifficulty,
  }) : super(const SessionState());

  Future<void> start({required String lessonId}) async {
    try {
      emit(state.copyWith(
        status: SessionStatus.loading,
        errorMessage: null,
      ));

      final lesson = await lessonRepository.getLessonById(lessonId);
      if (lesson == null || lesson.questions.isEmpty) {
        throw StateError('Lesson not found or contains no questions.');
      }

      final first = lesson.questions.firstWhere(
            (q) => q.difficulty == 'veryEasy',
        orElse: () => lesson.questions.first,
      );

      final sessionId = 'session_${DateTime.now().millisecondsSinceEpoch}';
      final initialDifficultyIndex =
      DifficultyMapper.toIndex(first.difficulty.toString());

      final session = SessionLog.newSession(
        id: sessionId,
        lessonId: lesson.id,
        initialDifficultyIndex: initialDifficultyIndex,
      );
      await sessionRepository.add(session);

      _questionStart = DateTime.now();

      emit(state.copyWith(
        status: SessionStatus.inProgress,
        lesson: lesson,
        question: first,
        questionIndex: 0,
        currentDifficulty: first.difficulty.toString(),
        totalAnswered: 0,
        correctAnswered: 0,
        correctStreak: 0,
        answers: const [],
        lastNextDifficulty: null,
        lastReason: null,
        lastSupportStrategy: null,
        lastSourceActionName: null,
        lastDecisionType: null,
        lastFoundExactMatch: null,
        sessionId: sessionId,
      ));
    } catch (e) {
      emit(state.copyWith(
        status: SessionStatus.error,
        errorMessage: e.toString(),
      ));
    }
  }

  Future<void> answer({required bool isCorrect}) async {
    if (state.status != SessionStatus.inProgress ||
        state.lesson == null ||
        state.question == null ||
        state.sessionId == null) {
      return;
    }

    final now = DateTime.now();
    final start = _questionStart ?? now;
    final rt = max(0.1, now.difference(start).inMilliseconds / 1000.0);

    final totalAnswered = state.totalAnswered + 1;
    final correctAnswered = state.correctAnswered + (isCorrect ? 1 : 0);
    final correctStreak = isCorrect ? (state.correctStreak + 1) : 0;

    final adaptiveState = computeUserState(
      currentDifficultyIndex: DifficultyMapper.toIndex(state.currentDifficulty),
      lastResponseTimeSec: rt,
    );

    final decision = decideNextDifficulty(
      adaptiveState,
      sessionId: state.sessionId,
      interactionId: 'answer_${DateTime.now().millisecondsSinceEpoch}',
      currentDifficultyRank: DifficultyMapper.toIndex(state.currentDifficulty),
    );

    final answerLog = AnswerLog(
      questionId: state.question!.id,
      difficulty: state.question!.difficulty,
      selectedIndex: 0,
      isCorrect: isCorrect,
      responseTimeSec: rt,
      at: DateTime.now(),
    );

    final updatedAnswers = [...state.answers, answerLog];

    final nextQ = _selectNextQuestion(
      lesson: state.lesson!,
      nextDifficulty: decision.name,
      fallbackDifficulty: state.currentDifficulty,
    );

    _questionStart = DateTime.now();

    emit(state.copyWith(
      totalAnswered: totalAnswered,
      correctAnswered: correctAnswered,
      correctStreak: correctStreak,
      lastResponseTimeSec: rt,
      lastNextDifficulty: decision.name,
      lastReason: decision.reason,
      lastSupportStrategy: decision.supportStrategy,
      lastSourceActionName: decision.sourceActionName,
      lastDecisionType: decision.decisionType,
      lastFoundExactMatch: decision.foundExactMatch,
      currentDifficulty: nextQ.difficulty.toString(),
      question: nextQ,
      questionIndex: state.questionIndex + 1,
      answers: updatedAnswers,
    ));

    final current = await sessionRepository.getById(state.sessionId!);
    if (current != null) {
      final updatedSession = current.copyWith(
        answers: updatedAnswers,
        totalQuestions: totalAnswered,
        correctAnswers: correctAnswered,
        finalDifficultyIndex:
        DifficultyMapper.toIndex(nextQ.difficulty.toString()),
        lastDecisionReason: decision.reason,
        lastNextDifficulty: decision.name,
      );
      await sessionRepository.update(updatedSession);
    }
  }

  Future<void> finish() async {
    if (state.status != SessionStatus.inProgress || state.sessionId == null) {
      return;
    }

    emit(state.copyWith(status: SessionStatus.finished));

    final current = await sessionRepository.getById(state.sessionId!);
    if (current != null) {
      final updated = current.copyWith(endedAt: DateTime.now());
      await sessionRepository.update(updated);
    }
  }

  Question _selectNextQuestion({
    required Lesson lesson,
    required String nextDifficulty,
    required String fallbackDifficulty,
  }) {
    final candidates =
    lesson.questions.where((q) => q.difficulty == nextDifficulty).toList();
    if (candidates.isNotEmpty) {
      return candidates[Random().nextInt(candidates.length)];
    }

    final fallback = lesson.questions
        .where((q) => q.difficulty == fallbackDifficulty)
        .toList();
    if (fallback.isNotEmpty) {
      return fallback[Random().nextInt(fallback.length)];
    }

    return lesson.questions.first;
  }
}