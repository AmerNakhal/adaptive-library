import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../data/models/session_log.dart';
import '../state/analytics_controller.dart';

class AnalyticsScreen extends StatelessWidget {
  const AnalyticsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (ctx) => AnalyticsCubit(
        sessionRepository: ctx.read(),
      )..load(),
      child: Scaffold(
        appBar: AppBar(title: const Text('Analytics')),
        body: BlocBuilder<AnalyticsCubit, AnalyticsState>(
          builder: (context, state) {
            if (state.status == AnalyticsStatus.loading) {
              return const Center(child: CircularProgressIndicator());
            }

            if (state.status == AnalyticsStatus.error) {
              return Center(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Text(state.errorMessage ?? 'Error'),
                ),
              );
            }

            if (state.sessions.isEmpty) {
              return const Center(
                child: Padding(
                  padding: EdgeInsets.all(16),
                  child: Text(
                    'No sessions yet. Complete an adaptive session first.',
                    textAlign: TextAlign.center,
                  ),
                ),
              );
            }

            final List<SessionLog> sessions =
            List<SessionLog>.from(state.sessions)
              ..sort((a, b) => a.startedAt.compareTo(b.startedAt));

            final double avgAccuracy = sessions
                .map((s) => s.accuracy)
                .fold<double>(0.0, (a, b) => a + b) /
                sessions.length;

            final double avgFinalDifficulty = sessions
                .map((s) => s.finalDifficultyIndex.toDouble())
                .fold<double>(0.0, (a, b) => a + b) /
                sessions.length;

            final SessionLog latest = sessions.last;

            return ListView(
              padding: const EdgeInsets.all(12),
              children: [
                _SummaryGrid(
                  totalSessions: sessions.length,
                  averageAccuracy: avgAccuracy,
                  averageFinalDifficulty: avgFinalDifficulty,
                  latestDifficultyIndex: latest.finalDifficultyIndex,
                ),
                const SizedBox(height: 12),
                _SectionCard(
                  title: 'Accuracy Trend',
                  subtitle: 'How learner accuracy changes across sessions',
                  child: SizedBox(
                    height: 220,
                    child: _AccuracyLineChart(sessions: sessions),
                  ),
                ),
                const SizedBox(height: 12),
                _SectionCard(
                  title: 'Questions vs Correct',
                  subtitle: 'Per-session performance breakdown',
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const _ChartLegend(
                        items: [
                          _LegendItem(label: 'Total Questions'),
                          _LegendItem(label: 'Correct Answers'),
                        ],
                      ),
                      const SizedBox(height: 10),
                      SizedBox(
                        height: 240,
                        child: _QuestionsBarChart(sessions: sessions),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                _SectionCard(
                  title: 'Final Difficulty Timeline',
                  subtitle:
                  'Final session difficulty progression (0=veryEasy … 4=veryHard)',
                  child: SizedBox(
                    height: 220,
                    child: _DifficultyTimelineChart(sessions: sessions),
                  ),
                ),
                const SizedBox(height: 12),
                _SectionCard(
                  title: 'Latest Adaptive Outcome',
                  subtitle: 'Most recent adaptive recommendation recorded',
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _InfoLine(
                        label: 'Lesson',
                        value: latest.lessonId,
                      ),
                      _InfoLine(
                        label: 'Last Next Difficulty',
                        value: latest.lastNextDifficulty ?? '-',
                      ),
                      _InfoLine(
                        label: 'Reason',
                        value: latest.lastDecisionReason ?? '-',
                      ),
                      _InfoLine(
                        label: 'Final Difficulty Index',
                        value: latest.finalDifficultyIndex.toString(),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                const Text(
                  'Sessions',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 10),
                ...sessions.asMap().entries.map((entry) {
                  final int index = entry.key;
                  final SessionLog session = entry.value;
                  final String accuracy =
                  (session.accuracy * 100).toStringAsFixed(1);

                  return Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Card(
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Session #${index + 1} • Lesson: ${session.lessonId}',
                              style: const TextStyle(
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              'Accuracy: $accuracy% • Questions: ${session.totalQuestions} • Correct: ${session.correctAnswers}',
                            ),
                            const SizedBox(height: 4),
                            Text(
                              'Final difficulty index: ${session.finalDifficultyIndex}',
                            ),
                            const SizedBox(height: 4),
                            Text(
                              'Last next difficulty: ${session.lastNextDifficulty ?? '-'}',
                            ),
                            const SizedBox(height: 4),
                            Text(
                              'Reason: ${session.lastDecisionReason ?? '-'}',
                            ),
                          ],
                        ),
                      ),
                    ),
                  );
                }),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _SummaryGrid extends StatelessWidget {
  final int totalSessions;
  final double averageAccuracy;
  final double averageFinalDifficulty;
  final int latestDifficultyIndex;

  const _SummaryGrid({
    required this.totalSessions,
    required this.averageAccuracy,
    required this.averageFinalDifficulty,
    required this.latestDifficultyIndex,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Row(
          children: [
            Expanded(
              child: _SummaryCard(
                title: 'Total Sessions',
                value: totalSessions.toString(),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _SummaryCard(
                title: 'Avg Accuracy',
                value: '${(averageAccuracy * 100).toStringAsFixed(1)}%',
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _SummaryCard(
                title: 'Avg Final Difficulty',
                value: averageFinalDifficulty.toStringAsFixed(2),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _SummaryCard(
                title: 'Latest Difficulty',
                value: latestDifficultyIndex.toString(),
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _SummaryCard extends StatelessWidget {
  final String title;
  final String value;

  const _SummaryCard({
    required this.title,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: TextStyle(
                color: Colors.white.withValues(alpha: 0.75),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              value,
              style: const TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.w800,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  final String title;
  final String subtitle;
  final Widget child;

  const _SectionCard({
    required this.title,
    required this.subtitle,
    required this.child,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w800,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              subtitle,
              style: TextStyle(
                color: Colors.white.withValues(alpha: 0.7),
              ),
            ),
            const SizedBox(height: 10),
            child,
          ],
        ),
      ),
    );
  }
}

class _LegendItem {
  final String label;

  const _LegendItem({required this.label});
}

class _ChartLegend extends StatelessWidget {
  final List<_LegendItem> items;

  const _ChartLegend({required this.items});

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 16,
      runSpacing: 8,
      children: items
          .map(
            (item) => Text(
          '• ${item.label}',
          style: const TextStyle(fontSize: 12),
        ),
      )
          .toList(),
    );
  }
}

class _InfoLine extends StatelessWidget {
  final String label;
  final String value;

  const _InfoLine({
    required this.label,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Text('$label: $value'),
    );
  }
}

class _AccuracyLineChart extends StatelessWidget {
  final List<SessionLog> sessions;

  const _AccuracyLineChart({required this.sessions});

  @override
  Widget build(BuildContext context) {
    final List<FlSpot> spots = <FlSpot>[];

    for (int i = 0; i < sessions.length; i++) {
      spots.add(FlSpot(i.toDouble(), sessions[i].accuracy));
    }

    return LineChart(
      LineChartData(
        minY: 0,
        maxY: 1,
        gridData: const FlGridData(show: true),
        borderData: FlBorderData(show: true),
        titlesData: FlTitlesData(
          leftTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 0.25,
              getTitlesWidget: (v, _) => Text(
                v.toStringAsFixed(2),
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          bottomTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 1,
              getTitlesWidget: (v, _) => Text(
                '#${v.toInt() + 1}',
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          topTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
          rightTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
        ),
        lineBarsData: [
          LineChartBarData(
            spots: spots,
            isCurved: true,
            barWidth: 3,
            dotData: FlDotData(show: sessions.length <= 12),
          ),
        ],
      ),
    );
  }
}

class _QuestionsBarChart extends StatelessWidget {
  final List<SessionLog> sessions;

  const _QuestionsBarChart({required this.sessions});

  @override
  Widget build(BuildContext context) {
    final List<BarChartGroupData> groups = <BarChartGroupData>[];

    for (int i = 0; i < sessions.length; i++) {
      final double total = sessions[i].totalQuestions.toDouble();
      final double correct = sessions[i].correctAnswers.toDouble();

      groups.add(
        BarChartGroupData(
          x: i,
          barRods: [
            BarChartRodData(toY: total, width: 8),
            BarChartRodData(toY: correct, width: 8),
          ],
          barsSpace: 6,
        ),
      );
    }

    final double maxY = sessions
        .map<double>((s) => s.totalQuestions.toDouble())
        .fold<double>(0, (a, b) => a > b ? a : b)
        .clamp(5.0, 50.0)
        .toDouble();

    return BarChart(
      BarChartData(
        maxY: maxY,
        barGroups: groups,
        gridData: const FlGridData(show: true),
        borderData: FlBorderData(show: true),
        titlesData: FlTitlesData(
          leftTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 5,
              getTitlesWidget: (v, _) => Text(
                v.toInt().toString(),
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          bottomTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 1,
              getTitlesWidget: (v, _) => Text(
                '#${v.toInt() + 1}',
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          topTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
          rightTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
        ),
      ),
    );
  }
}

class _DifficultyTimelineChart extends StatelessWidget {
  final List<SessionLog> sessions;

  const _DifficultyTimelineChart({required this.sessions});

  @override
  Widget build(BuildContext context) {
    final List<FlSpot> spots = <FlSpot>[];

    for (int i = 0; i < sessions.length; i++) {
      spots.add(
        FlSpot(i.toDouble(), sessions[i].finalDifficultyIndex.toDouble()),
      );
    }

    return LineChart(
      LineChartData(
        minY: 0,
        maxY: 4,
        gridData: const FlGridData(show: true),
        borderData: FlBorderData(show: true),
        titlesData: FlTitlesData(
          leftTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 1,
              getTitlesWidget: (v, _) => Text(
                v.toInt().toString(),
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          bottomTitles: AxisTitles(
            sideTitles: SideTitles(
              showTitles: true,
              interval: 1,
              getTitlesWidget: (v, _) => Text(
                '#${v.toInt() + 1}',
                style: const TextStyle(fontSize: 10),
              ),
            ),
          ),
          topTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
          rightTitles: const AxisTitles(
            sideTitles: SideTitles(showTitles: false),
          ),
        ),
        lineBarsData: [
          LineChartBarData(
            spots: spots,
            isCurved: false,
            barWidth: 3,
            dotData: FlDotData(show: sessions.length <= 15),
          ),
        ],
      ),
    );
  }
}