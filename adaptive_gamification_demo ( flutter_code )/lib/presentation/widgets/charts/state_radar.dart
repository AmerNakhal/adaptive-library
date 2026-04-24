import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

class StateRadar extends StatelessWidget {
  final double engagement; // 0..1
  final double motivation; // 0..1
  final double flow; // 0..1
  final double performance; // 0..1

  const StateRadar({
    super.key,
    required this.engagement,
    required this.motivation,
    required this.flow,
    required this.performance,
  });

  @override
  Widget build(BuildContext context) {
    final values = [
      engagement.clamp(0.0, 1.0),
      motivation.clamp(0.0, 1.0),
      flow.clamp(0.0, 1.0),
      performance.clamp(0.0, 1.0),
    ];

    return RadarChart(
      RadarChartData(
        radarTouchData: RadarTouchData(enabled: false),
        tickCount: 4,
        ticksTextStyle: TextStyle(color: Colors.white.withOpacity(0.45), fontSize: 10),
        radarBorderData: BorderSide(color: Colors.white.withOpacity(0.2)),
        gridBorderData: BorderSide(color: Colors.white.withOpacity(0.15)),
        titleTextStyle: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
        getTitle: (index, angle) {
          const titles = ['Eng', 'Mot', 'Flow', 'Perf'];
          return RadarChartTitle(text: titles[index]);
        },
        dataSets: [
          RadarDataSet(
            fillColor: Colors.blue.withOpacity(0.25),
            borderColor: Colors.blueAccent.withOpacity(0.9),
            borderWidth: 2,
            entryRadius: 2,
            dataEntries: values.map((v) => RadarEntry(value: v)).toList(),
          ),
        ],
      ),
    );
  }
}