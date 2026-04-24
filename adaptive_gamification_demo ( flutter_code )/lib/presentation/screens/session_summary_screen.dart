import 'package:flutter/material.dart';

import '../../core/routing/routes.dart';

class SessionSummaryScreen extends StatelessWidget {
  const SessionSummaryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final Map<String, dynamic> args =
        (ModalRoute.of(context)?.settings.arguments as Map?)
            ?.cast<String, dynamic>() ??
            <String, dynamic>{};

    final String lessonId = (args['lessonId'] ?? '').toString();
    final int answered = _asInt(args['answered'], fallback: 0);
    final int correct = _asInt(args['correct'], fallback: 0);
    final String lastDifficulty =
    (args['lastDifficulty'] ?? 'medium').toString();
    final String? lastReason = args['lastReason']?.toString();
    final String? lastNextDifficulty = args['lastNextDifficulty']?.toString();

    final double accuracyPercent =
    answered == 0 ? 0.0 : (correct / answered) * 100.0;

    return Scaffold(
      appBar: AppBar(title: const Text('Session Summary')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: ListTile(
              title: Text('Lesson: $lessonId'),
              subtitle: Text('Answered: $answered • Correct: $correct'),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: ListTile(
              title: const Text('Final Accuracy'),
              subtitle: Text('${accuracyPercent.toStringAsFixed(1)}%'),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: ListTile(
              title: const Text('Final Difficulty'),
              subtitle: Text(lastDifficulty),
            ),
          ),
          if (lastNextDifficulty != null || lastReason != null) ...[
            const SizedBox(height: 12),
            Card(
              child: ListTile(
                title: const Text('Last Adaptive Decision'),
                subtitle: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (lastNextDifficulty != null)
                      Text(
                        'Recommended next difficulty: $lastNextDifficulty',
                      ),
                    if (lastReason != null) ...[
                      const SizedBox(height: 4),
                      Text('Reason: $lastReason'),
                    ],
                  ],
                ),
              ),
            ),
          ],
          const SizedBox(height: 20),
          SizedBox(
            width: double.infinity,
            child: ElevatedButton(
              onPressed: () {
                Navigator.popUntil(
                  context,
                  ModalRoute.withName(Routes.home),
                );
              },
              child: const Text('Back to Dashboard'),
            ),
          ),
        ],
      ),
    );
  }

  static int _asInt(dynamic value, {required int fallback}) {
    if (value is int) return value;
    if (value is num) return value.toInt();
    return fallback;
  }
}