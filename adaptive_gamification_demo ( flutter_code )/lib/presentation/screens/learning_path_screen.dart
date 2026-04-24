import 'package:flutter/material.dart';

import '../../core/routing/routes.dart';

class LearningPathScreen extends StatelessWidget {
  const LearningPathScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Learning Path')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: const [
                  Text(
                    'Choose a Learning Track',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  SizedBox(height: 8),
                  Text(
                    'Select a lesson path to begin an adaptive session. '
                        'The system will adjust difficulty dynamically based on '
                        'your accuracy, response time, and answer streak.',
                    style: TextStyle(height: 1.4),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          _LearningPathCard(
            title: 'Networking Basics',
            subtitle: 'IP, Ports, DNS, TCP/UDP',
            lessonId: 'L1',
            icon: Icons.router_outlined,
          ),
          const SizedBox(height: 12),
          _LearningPathCard(
            title: 'Web Security',
            subtitle: 'Sessions, Cookies, MFA',
            lessonId: 'L2',
            icon: Icons.security_outlined,
          ),
          const SizedBox(height: 12),
          _LearningPathCard(
            title: 'Threats & Defense',
            subtitle: 'Phishing, Malware, Least Privilege',
            lessonId: 'L3',
            icon: Icons.shield_outlined,
          ),
        ],
      ),
    );
  }
}

class _LearningPathCard extends StatelessWidget {
  final String title;
  final String subtitle;
  final String lessonId;
  final IconData icon;

  const _LearningPathCard({
    required this.title,
    required this.subtitle,
    required this.lessonId,
    required this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(12),
      onTap: () {
        Navigator.pushNamed(
          context,
          Routes.lesson,
          arguments: <String, dynamic>{'lessonId': lessonId},
        );
      },
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, size: 28),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: const TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      subtitle,
                      style: const TextStyle(height: 1.3),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'Lesson ID: $lessonId',
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.white.withValues(alpha: 0.7),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 8),
              const Icon(Icons.play_arrow),
            ],
          ),
        ),
      ),
    );
  }
}