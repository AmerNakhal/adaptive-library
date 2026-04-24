import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../core/routing/routes.dart';
import '../../data/models/question.dart';
import '../../data/models/session_log.dart';
import '../../data/repositories/lesson_repository.dart';
import '../../data/repositories/session_repository.dart';
import '../../domain/services/progression_service.dart';
import '../../domain/services/streak_service.dart';
import '../../domain/services/telemetry_service.dart';
import '../../domain/usecases/compute_user_state.dart';
import '../../domain/usecases/decide_next_difficulty.dart';
import '../../integration/adaptive/difficulty_mapper.dart';
import '../../integration/adaptive/engine_provider.dart';

class AdaptiveSessionScreen extends StatefulWidget {
  const AdaptiveSessionScreen({super.key});

  @override
  State<AdaptiveSessionScreen> createState() => _AdaptiveSessionScreenState();
}

class _AdaptiveSessionScreenState extends State<AdaptiveSessionScreen> {
  String lessonId = 'L1';
  String currentDifficulty = 'veryEasy';

  int correctStreak = 0;
  int totalAnswered = 0;
  int totalCorrect = 0;

  String? lastNextDifficulty;
  String? lastReason;
  String? lastSupportStrategy;
  String? lastSourceActionName;
  String? lastDecisionType;
  String? lastLookupKey;
  bool? lastFoundExactMatch;

  Question? question;

  final Set<String> usedQuestionIds = <String>{};
  final List<AnswerLog> _answers = <AnswerLog>[];
  final List<Map<String, String>> timeline = <Map<String, String>>[];

  final TelemetryService _telemetry = TelemetryService();
  final StreakService _streak = StreakService();
  final ProgressionService _progression = ProgressionService();

  DateTime? _questionStart;

  bool _initialized = false;
  bool _loadingQuestion = false;
  bool _submittingAnswer = false;
  bool _sessionFinished = false;
  String? _screenError;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_initialized) return;
    _initialized = true;
    _bootstrapSession();
  }

  Future<void> _bootstrapSession() async {
    try {
      final Map<String, dynamic> args =
          (ModalRoute.of(context)?.settings.arguments as Map?)
              ?.cast<String, dynamic>() ??
              <String, dynamic>{};

      lessonId = (args['lessonId'] ?? lessonId).toString();

      await context.read<SessionRepository>().startSession(
        sessionId: 'sess_${DateTime.now().millisecondsSinceEpoch}',
        lessonId: lessonId,
        initialDifficultyIndex: DifficultyMapper.toIndex(currentDifficulty),
      );

      await _loadNextQuestion();
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _screenError = error.toString();
      });
    }
  }

  Future<void> _loadNextQuestion() async {
    if (_sessionFinished) return;

    setState(() {
      _loadingQuestion = true;
      _screenError = null;
    });

    try {
      final LessonRepository repo = context.read<LessonRepository>();

      final Question nextQuestion = await repo.pickQuestion(
        lessonId: lessonId,
        difficultyLabel: currentDifficulty,
        excludeIds: usedQuestionIds,
      );

      if (!mounted) return;

      setState(() {
        question = nextQuestion;
        usedQuestionIds.add(nextQuestion.id);
        _questionStart = DateTime.now();
        _loadingQuestion = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _loadingQuestion = false;
        _screenError = error.toString();
      });
    }
  }

  Future<void> _answer(int selectedIndex) async {
    if (_submittingAnswer || _loadingQuestion || _sessionFinished) return;

    final Question? currentQuestion = question;
    if (currentQuestion == null) return;

    setState(() {
      _submittingAnswer = true;
      _screenError = null;
    });

    try {
      final DateTime now = DateTime.now();
      final DateTime start = _questionStart ?? now;
      final double responseTimeSec =
      max(0.1, now.difference(start).inMilliseconds / 1000.0);

      final bool isCorrect = currentQuestion.isCorrect(selectedIndex);

      final AnswerLog answerLog = AnswerLog(
        questionId: currentQuestion.id,
        difficulty: currentQuestion.difficulty,
        selectedIndex: selectedIndex,
        isCorrect: isCorrect,
        responseTimeSec: responseTimeSec,
        at: DateTime.now(),
      );

      _answers.add(answerLog);

      _telemetry.addAnswer(answerLog);
      _streak.onAnswer(isCorrect);

      totalAnswered = _telemetry.totalAnswered;
      totalCorrect = _telemetry.totalCorrect;
      correctStreak = _streak.streak;

      final computeUserState = ComputeUserState(
        telemetry: _telemetry,
        streak: _streak,
      );

      final decideNextDifficulty = DecideNextDifficulty(
        library: EngineProvider.library,
        progression: _progression,
      );

      final adaptiveState = computeUserState(
        currentDifficultyIndex: DifficultyMapper.toIndex(currentDifficulty),
        lastResponseTimeSec: responseTimeSec.clamp(0.0, 60.0),
      );

      final decision = decideNextDifficulty(
        adaptiveState,
        sessionId: 'demo_session_$lessonId',
        interactionId: 'answer_${DateTime.now().millisecondsSinceEpoch}',
        currentDifficultyRank: DifficultyMapper.toIndex(currentDifficulty),
      );

      final String beforeDifficulty = currentDifficulty;
      currentDifficulty = DifficultyMapper.clampToKnown(decision.name);

      await context.read<SessionRepository>().saveIncrementalAnswers(_answers);

      timeline.add(<String, String>{
        'before': beforeDifficulty,
        'after': currentDifficulty,
        'reason': decision.reason,
        'match': decision.foundExactMatch ? 'exact' : 'fallback',
      });

      if (timeline.length > 5) {
        timeline.removeAt(0);
      }

      lastNextDifficulty = decision.name;
      lastReason = decision.reason;
      lastSupportStrategy = decision.supportStrategy;
      lastSourceActionName = decision.sourceActionName;
      lastDecisionType = decision.decisionType;
      lastLookupKey = decision.lookupKey;
      lastFoundExactMatch = decision.foundExactMatch;

      if (!mounted) return;

      setState(() {
        question = null;
      });

      await _loadNextQuestion();
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _screenError = error.toString();
      });
    } finally {
      if (!mounted) return;
      setState(() {
        _submittingAnswer = false;
      });
    }
  }

  Future<void> _finish() async {
    if (_sessionFinished) return;

    _sessionFinished = true;

    await context.read<SessionRepository>().endSession(
      finalDifficultyLabel: currentDifficulty,
      lastReason: lastReason,
      lastNextDifficulty: lastNextDifficulty,
    );

    if (!mounted) return;

    Navigator.pushNamed(
      context,
      Routes.summary,
      arguments: <String, dynamic>{
        'lessonId': lessonId,
        'answered': totalAnswered,
        'correct': totalCorrect,
        'lastDifficulty': currentDifficulty,
        'lastReason': lastReason,
        'lastNextDifficulty': lastNextDifficulty,
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final double accuracy =
    totalAnswered == 0 ? 0.0 : (totalCorrect / totalAnswered);
    final double difficultyProgress =
        (_progression.difficultyNameToIndex(currentDifficulty) + 1) / 5.0;

    return Scaffold(
      appBar: AppBar(
        title: Text('Adaptive Session • $currentDifficulty'),
        actions: [
          IconButton(
            onPressed: _finish,
            icon: const Icon(Icons.flag),
            tooltip: 'Finish',
          ),
        ],
      ),
      body: _screenError != null
          ? _ErrorView(message: _screenError!)
          : _loadingQuestion && question == null
          ? const Center(child: CircularProgressIndicator())
          : question == null
          ? _EmptyQuestionView(onFinish: _finish)
          : Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Lesson: $lessonId',
              style: const TextStyle(
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Expanded(
                  child: LinearProgressIndicator(
                    value: difficultyProgress,
                    minHeight: 10,
                  ),
                ),
                const SizedBox(width: 12),
                _chip('Streak', '$correctStreak'),
                const SizedBox(width: 8),
                _chip(
                  'Acc',
                  '${(accuracy * 100).toStringAsFixed(0)}%',
                ),
              ],
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      question!.prompt,
                      style: const TextStyle(
                        fontSize: 18,
                        height: 1.4,
                      ),
                    ),
                    const SizedBox(height: 12),
                    ...question!.options.asMap().entries.map(
                          (entry) {
                        return Container(
                          width: double.infinity,
                          margin:
                          const EdgeInsets.only(bottom: 10),
                          child: OutlinedButton(
                            onPressed: _submittingAnswer
                                ? null
                                : () => _answer(entry.key),
                            child: Text(entry.value),
                          ),
                        );
                      },
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
            if (lastNextDifficulty != null)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Adaptive Decision',
                        style: TextStyle(
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        'Next Difficulty: $lastNextDifficulty',
                      ),
                      const SizedBox(height: 4),
                      Text('Reason: ${lastReason ?? '-'}'),
                      const SizedBox(height: 4),
                      Text(
                        'Support Strategy: ${lastSupportStrategy ?? '-'}',
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Source Action: ${lastSourceActionName ?? '-'}',
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Decision Type: ${lastDecisionType ?? '-'}',
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Lookup Key: ${lastLookupKey ?? '-'}',
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Lookup: ${(lastFoundExactMatch ?? false) ? 'Exact Match' : 'Fallback'}',
                      ),
                    ],
                  ),
                ),
              ),
            const SizedBox(height: 12),
            if (timeline.isNotEmpty)
              Expanded(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(
                      crossAxisAlignment:
                      CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Session Timeline (last 5)',
                          style: TextStyle(
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 10),
                        Expanded(
                          child: ListView.builder(
                            itemCount: timeline.length,
                            itemBuilder: (context, index) {
                              final Map<String, String> item =
                              timeline[index];
                              return Padding(
                                padding: const EdgeInsets.only(
                                  bottom: 10,
                                ),
                                child: Text(
                                  '${index + 1}) ${item['before']} → ${item['after']} | ${item['match']} | ${item['reason']}',
                                ),
                              );
                            },
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _chip(String label, String value) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: Colors.white24),
      ),
      child: Text(
        '$label: $value',
        style: const TextStyle(fontSize: 12),
      ),
    );
  }
}

class _ErrorView extends StatelessWidget {
  final String message;

  const _ErrorView({required this.message});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: SelectableText(
          'Something went wrong:\n\n$message',
          textAlign: TextAlign.center,
        ),
      ),
    );
  }
}

class _EmptyQuestionView extends StatelessWidget {
  final Future<void> Function() onFinish;

  const _EmptyQuestionView({required this.onFinish});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text(
              'No more questions are available for this session.',
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 12),
            ElevatedButton(
              onPressed: onFinish,
              child: const Text('Finish Session'),
            ),
          ],
        ),
      ),
    );
  }
}