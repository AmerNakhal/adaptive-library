import 'package:flutter/material.dart';

import 'app.dart';
import 'integration/adaptive/engine_provider.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  String? initializationError;

  try {
    await EngineProvider.init(
      policyAssetPath: 'assets/policies/adaptive_policy.json',
    );
  } catch (error) {
    initializationError = error.toString();
  }

  runApp(
    DemoApp(
      initializationError: initializationError,
    ),
  );
}