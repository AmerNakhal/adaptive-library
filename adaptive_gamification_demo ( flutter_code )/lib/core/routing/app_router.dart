import 'package:flutter/material.dart';

import '../../presentation/screens/about_screen.dart';
import '../../presentation/screens/adaptive_session_screen.dart';
import '../../presentation/screens/analytics_screen.dart';
import '../../presentation/screens/home_dashboard_screen.dart';
import '../../presentation/screens/learning_path_screen.dart';
import '../../presentation/screens/lesson_screen.dart';
import '../../presentation/screens/onboarding_screen.dart';
import '../../presentation/screens/session_summary_screen.dart';
import '../../presentation/screens/settings_screen.dart';
import '../../presentation/screens/splash_screen.dart';
import 'routes.dart';

/// Central router for the demo application.
class AppRouter {
  /// Generates application routes from the provided [settings].
  static Route<dynamic> onGenerateRoute(RouteSettings settings) {
    switch (settings.name) {
      case Routes.splash:
        return _page(const SplashScreen(), settings);

      case Routes.onboarding:
        return _page(const OnboardingScreen(), settings);

      case Routes.home:
        return _page(const HomeDashboardScreen(), settings);

      case Routes.learningPath:
        return _page(const LearningPathScreen(), settings);

      case Routes.lesson:
        return _page(const LessonScreen(), settings);

      case Routes.adaptiveSession:
        return _page(const AdaptiveSessionScreen(), settings);

      case Routes.summary:
        return _page(const SessionSummaryScreen(), settings);

      case Routes.analytics:
        return _page(const AnalyticsScreen(), settings);

      case Routes.settings:
        return _page(const SettingsScreen(), settings);

      case Routes.about:
        return _page(const AboutScreen(), settings);

      default:
        return _page(_NotFoundScreen(routeName: settings.name), settings);
    }
  }

  static MaterialPageRoute<dynamic> _page(
      Widget child,
      RouteSettings settings,
      ) {
    return MaterialPageRoute<dynamic>(
      settings: settings,
      builder: (_) => child,
    );
  }
}

class _NotFoundScreen extends StatelessWidget {
  final String? routeName;

  const _NotFoundScreen({this.routeName});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Route Not Found')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Text(
          '404: ${routeName ?? 'unknown'}',
          style: Theme.of(context).textTheme.titleMedium,
        ),
      ),
    );
  }
}