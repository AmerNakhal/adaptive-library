import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import 'core/config/constants.dart';
import 'core/routing/app_router.dart';
import 'core/routing/routes.dart';
import 'core/theme/app_theme.dart';
import 'data/repositories/lesson_repository.dart';
import 'data/repositories/session_repository.dart';
import 'data/sources/local_lesson_source.dart';

class DemoApp extends StatelessWidget {
  final String? initializationError;

  const DemoApp({
    super.key,
    this.initializationError,
  });

  @override
  Widget build(BuildContext context) {
    final bool hasInitializationError =
        initializationError != null && initializationError!.trim().isNotEmpty;

    if (hasInitializationError) {
      return MaterialApp(
        title: 'Adaptive Gamification Demo',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.dark(),
        home: Scaffold(
          appBar: AppBar(
            title: const Text('Adaptive Engine Initialization Error'),
          ),
          body: Padding(
            padding: const EdgeInsets.all(16),
            child: SelectableText(
              'The application failed to initialize the adaptive runtime engine.\n\n'
                  '$initializationError',
              style: const TextStyle(fontSize: 14),
            ),
          ),
        ),
      );
    }

    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider<LessonRepository>(
          create: (_) => LessonRepository(
            source: LocalLessonSource(
              assetPath: AppConstants.lessonBankAssetPath,
            ),
          ),
        ),
        RepositoryProvider<SessionRepository>(
          create: (_) => SessionRepository(),
        ),
      ],
      child: MaterialApp(
        title: 'Adaptive Gamification Demo',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.dark(),
        initialRoute: Routes.splash,
        onGenerateRoute: AppRouter.onGenerateRoute,
      ),
    );
  }
}