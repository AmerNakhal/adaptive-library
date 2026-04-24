import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class PerfChart extends StatelessWidget {
  final List<double> accuracyTimeline; // 0..1

  const PerfChart({super.key, required this.accuracyTimeline});

  @override
  Widget build(BuildContext context) {
    final spots = <FlSpot>[];
    for (int i = 0; i < accuracyTimeline.length; i++) {
      spots.add(FlSpot(i.toDouble(), accuracyTimeline[i].clamp(0.0, 1.0)));
    }

    return LineChart(
      LineChartData(
        minY: 0,
        maxY: 1,
        titlesData: const FlTitlesData(show: true),
        gridData: const FlGridData(show: true),
        borderData: FlBorderData(show: false),
        lineBarsData: [
          LineChartBarData(
            spots: spots,
            isCurved: true,
            barWidth: 3,
            dotData: const FlDotData(show: false),
          ),
        ],
      ),
    );
  }
}