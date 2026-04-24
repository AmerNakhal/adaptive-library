import 'package:flutter/material.dart';

import 'difficulty_chip.dart';

class DecisionExplainCard extends StatelessWidget {
  final String? reason;
  final String? nextDifficulty;
  final String? supportStrategy;
  final String? sourceActionName;
  final String? decisionType;
  final bool? foundExactMatch;

  const DecisionExplainCard({
    super.key,
    required this.reason,
    required this.nextDifficulty,
    this.supportStrategy,
    this.sourceActionName,
    this.decisionType,
    this.foundExactMatch,
  });

  @override
  Widget build(BuildContext context) {
    if (reason == null || nextDifficulty == null) {
      return const SizedBox.shrink();
    }

    final textTheme = Theme.of(context).textTheme;
    final secondaryTextColor = Colors.white.withValues(alpha: 0.85);

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'AdaptiveGamificationLibrary Output',
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              'Decision returned through the reusable adaptive_gamification '
                  'library integration layer.',
              style: textTheme.bodySmall?.copyWith(
                color: Colors.white.withValues(alpha: 0.65),
                height: 1.3,
              ) ??
                  TextStyle(
                    color: Colors.white.withValues(alpha: 0.65),
                    height: 1.3,
                  ),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                const Text(
                  'Next: ',
                  style: TextStyle(fontWeight: FontWeight.w600),
                ),
                DifficultyChip(difficulty: nextDifficulty!),
              ],
            ),
            const SizedBox(height: 10),
            Text(
              reason!,
              style: textTheme.bodyMedium?.copyWith(
                color: secondaryTextColor,
              ) ??
                  TextStyle(color: secondaryTextColor),
            ),
            if (supportStrategy != null ||
                sourceActionName != null ||
                decisionType != null ||
                foundExactMatch != null) ...[
              const SizedBox(height: 12),
              if (supportStrategy != null)
                _MetaRow(
                  label: 'Support Strategy',
                  value: supportStrategy!,
                ),
              if (sourceActionName != null)
                _MetaRow(
                  label: 'Source Action',
                  value: sourceActionName!,
                ),
              if (decisionType != null)
                _MetaRow(
                  label: 'Decision Type',
                  value: decisionType!,
                ),
              if (foundExactMatch != null)
                _MetaRow(
                  label: 'Policy Lookup',
                  value: foundExactMatch! ? 'Exact Match' : 'Fallback',
                ),
            ],
          ],
        ),
      ),
    );
  }
}

class _MetaRow extends StatelessWidget {
  final String label;
  final String value;

  const _MetaRow({
    required this.label,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 125,
            child: Text(
              '$label:',
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
          Expanded(
            child: Text(value),
          ),
        ],
      ),
    );
  }
}