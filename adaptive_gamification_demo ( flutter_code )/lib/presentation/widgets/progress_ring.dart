import 'package:flutter/material.dart';

class ProgressRing extends StatelessWidget {
  final double value; // 0..1
  final String label;

  const ProgressRing({super.key, required this.value, required this.label});

  @override
  Widget build(BuildContext context) {
    final v = value.clamp(0.0, 1.0);
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        SizedBox(
          width: 70,
          height: 70,
          child: Stack(
            alignment: Alignment.center,
            children: [
              CircularProgressIndicator(value: v, strokeWidth: 8),
              Text('${(v * 100).toStringAsFixed(0)}%', style: const TextStyle(fontWeight: FontWeight.w700)),
            ],
          ),
        ),
        const SizedBox(height: 8),
        Text(label, style: TextStyle(color: Colors.white.withOpacity(0.75))),
      ],
    );
  }
}