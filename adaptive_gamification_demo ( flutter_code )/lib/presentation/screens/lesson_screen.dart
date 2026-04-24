import 'package:flutter/material.dart';

import '../../core/routing/routes.dart';

class LessonScreen extends StatelessWidget {
  const LessonScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final Map<String, dynamic> args =
        (ModalRoute.of(context)?.settings.arguments as Map?)
            ?.cast<String, dynamic>() ??
            <String, dynamic>{};

    final String lessonId = (args['lessonId'] ?? 'L1').toString();
    final _LessonMeta lesson = _lessonMetaFor(lessonId);

    return Scaffold(
      appBar: AppBar(title: const Text('Lesson')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(lesson.icon, size: 30),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            lesson.title,
                            style: const TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 6),
                          Text(
                            'Lesson ID: $lessonId',
                            style: TextStyle(
                              color: Colors.white.withValues(alpha: 0.7),
                            ),
                          ),
                          const SizedBox(height: 10),
                          Text(
                            lesson.description,
                            style: const TextStyle(height: 1.4),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: const [
                    Text(
                      'What will happen next?',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    SizedBox(height: 10),
                    Text('• You will answer lesson questions interactively.'),
                    SizedBox(height: 6),
                    Text(
                      '• The system will monitor accuracy, response time, and streak.',
                    ),
                    SizedBox(height: 6),
                    Text(
                      '• The adaptive engine will recommend the next difficulty dynamically.',
                    ),
                  ],
                ),
              ),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () {
                  Navigator.pushNamed(
                    context,
                    Routes.adaptiveSession,
                    arguments: <String, dynamic>{'lessonId': lessonId},
                  );
                },
                child: const Text('Start Adaptive Session'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  _LessonMeta _lessonMetaFor(String lessonId) {
    switch (lessonId) {
      case 'L1':
        return const _LessonMeta(
          title: 'Networking Basics',
          description:
          'Review foundational concepts such as IP addressing, ports, DNS, and TCP/UDP behavior before starting the adaptive question session.',
          icon: Icons.router_outlined,
        );
      case 'L2':
        return const _LessonMeta(
          title: 'Web Security',
          description:
          'Explore core web security concepts such as sessions, cookies, and multifactor authentication before beginning the adaptive session.',
          icon: Icons.security_outlined,
        );
      case 'L3':
        return const _LessonMeta(
          title: 'Threats & Defense',
          description:
          'Focus on common cybersecurity threats and defensive practices, including phishing, malware awareness, and least-privilege thinking.',
          icon: Icons.shield_outlined,
        );
      default:
        return const _LessonMeta(
          title: 'Lesson Overview',
          description:
          'This lesson introduces the topic before starting the adaptive session.',
          icon: Icons.menu_book_outlined,
        );
    }
  }
}

class _LessonMeta {
  final String title;
  final String description;
  final IconData icon;

  const _LessonMeta({
    required this.title,
    required this.description,
    required this.icon,
  });
}