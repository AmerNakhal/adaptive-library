import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class DifficultyTimeline extends StatelessWidget {
  final List<String> difficultyTimeline;

  const DifficultyTimeline({super.key, required this.difficultyTimeline});

  double _map(String d) {
    switch (d) {
      case 'veryEasy':
        return 0.0;
      case 'easy':
        return 1.0;
      case 'medium':
        return 2.0;
      case 'hard':
        return 3.0;
      case 'veryHard':
        return 4.0;
      default:
        return 2.0;
    }
  }

  @override
  Widget build(BuildContext context) {
    final spots = <FlSpot>[];
    for (int i = 0; i < difficultyTimeline.length; i++) {
      spots.add(FlSpot(i.toDouble(), _map(difficultyTimeline[i])));
    }

    return LineChart(
      LineChartData(
        minY: 0,
        maxY: 4,
        gridData: const FlGridData(show: true),
        borderData: FlBorderData(show: false),
        titlesData: const FlTitlesData(show: true),
        lineBarsData: [
          LineChartBarData(
            spots: spots,
            isCurved: false,
            barWidth: 3,
            dotData: const FlDotData(show: true),
          ),
        ],
      ),
    );
  }
}