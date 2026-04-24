import 'package:flutter/material.dart';

class DifficultyChip extends StatelessWidget {
  final String difficulty;

  const DifficultyChip({super.key, required this.difficulty});

  Color _color() {
    switch (difficulty) {
      case 'veryEasy':
        return Colors.green.shade400;
      case 'easy':
        return Colors.green;
      case 'medium':
        return Colors.orange;
      case 'hard':
        return Colors.redAccent;
      case 'veryHard':
        return Colors.red;
      default:
        return Colors.blueGrey;
    }
  }

  String _label() {
    switch (difficulty) {
      case 'veryEasy':
        return 'Very Easy';
      case 'easy':
        return 'Easy';
      case 'medium':
        return 'Medium';
      case 'hard':
        return 'Hard';
      case 'veryHard':
        return 'Very Hard';
      default:
        return difficulty;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Chip(
      label: Text(_label(), style: const TextStyle(fontWeight: FontWeight.w600)),
      backgroundColor: _color().withOpacity(0.18),
      side: BorderSide(color: _color().withOpacity(0.6)),
    );
  }
}