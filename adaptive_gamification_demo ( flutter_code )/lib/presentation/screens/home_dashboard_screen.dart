import 'package:flutter/material.dart';

import '../../core/routing/routes.dart';
import '../../integration/adaptive/engine_provider.dart';

class HomeDashboardScreen extends StatelessWidget {
  const HomeDashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final bool engineReady = EngineProvider.isReady;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Adaptive Learning Demo',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'This demo showcases a Flutter-based adaptive educational system '
                        'powered by an offline-trained reinforcement learning policy.',
                    style: TextStyle(height: 1.4),
                  ),
                  const SizedBox(height: 12),
                  _statusChip(
                    label: 'Adaptive Engine',
                    value: engineReady ? 'Ready' : 'Not Ready',
                    isReady: engineReady,
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          _DashboardTile(
            icon: Icons.route_outlined,
            title: 'Learning Path',
            subtitle: 'Pick a lesson track and start an adaptive session.',
            onTap: () => Navigator.pushNamed(context, Routes.learningPath),
          ),
          const SizedBox(height: 12),
          _DashboardTile(
            icon: Icons.analytics_outlined,
            title: 'Analytics',
            subtitle: 'Review session trends, accuracy, and adaptive outcomes.',
            onTap: () => Navigator.pushNamed(context, Routes.analytics),
          ),
          const SizedBox(height: 12),
          _DashboardTile(
            icon: Icons.settings_outlined,
            title: 'Settings',
            subtitle: 'Inspect demo options, policy setup, and app preferences.',
            onTap: () => Navigator.pushNamed(context, Routes.settings),
          ),
          const SizedBox(height: 12),
          _DashboardTile(
            icon: Icons.info_outline,
            title: 'About',
            subtitle:
            'Read about the project, architecture, and research context.',
            onTap: () => Navigator.pushNamed(context, Routes.about),
          ),
        ],
      ),
    );
  }

  Widget _statusChip({
    required String label,
    required String value,
    required bool isReady,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(999),
        border: Border.all(
          color: isReady
              ? Colors.greenAccent.withValues(alpha: 0.4)
              : Colors.redAccent.withValues(alpha: 0.4),
        ),
      ),
      child: Text(
        '$label: $value',
        style: const TextStyle(
          fontSize: 12,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }
}

class _DashboardTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _DashboardTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(12),
      onTap: onTap,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Row(
            children: [
              Icon(icon, size: 26),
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
                  ],
                ),
              ),
              const Icon(Icons.chevron_right),
            ],
          ),
        ),
      ),
    );
  }
}