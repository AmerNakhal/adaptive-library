import 'package:adaptive_gamification/adaptive_gamification.dart';

import '../../core/config/constants.dart';
import 'policy_bootstrapper.dart';

/// Central provider for the adaptive gamification library used by the demo
/// application.
///
/// Responsibilities:
/// - one-time library initialization
/// - optional forced reload
/// - exposing readiness state
/// - exposing initialization errors for UI/debug handling
class EngineProvider {
  static AdaptiveGamificationLibrary? _library;
  static Object? _initializationError;

  /// Whether the adaptive gamification library is initialized and ready.
  static bool get isReady => _library != null;

  /// Returns the initialized library or `null` if not ready.
  static AdaptiveGamificationLibrary? get libraryOrNull => _library;

  /// Returns the initialized adaptive gamification library.
  ///
  /// Throws a [StateError] if the library has not been initialized yet.
  static AdaptiveGamificationLibrary get library {
    final currentLibrary = _library;
    if (currentLibrary == null) {
      throw StateError(
        'AdaptiveGamificationLibrary is not initialized. '
            'Call EngineProvider.init() before accessing EngineProvider.library.',
      );
    }
    return currentLibrary;
  }

  /// Backward-compatible alias used by older demo code.
  ///
  /// Prefer [library] in new code.
  static AdaptiveGamificationLibrary get engine => library;

  /// Backward-compatible nullable alias used by older demo code.
  ///
  /// Prefer [libraryOrNull] in new code.
  static AdaptiveGamificationLibrary? get engineOrNull => libraryOrNull;

  /// Returns the last initialization error, if any.
  static Object? get initializationError => _initializationError;

  /// Initializes the adaptive gamification library.
  ///
  /// If [forceReload] is `false` and the library is already initialized,
  /// the method returns immediately.
  static Future<void> init({
    String? policyAssetPath,
    bool forceReload = false,
  }) async {
    if (_library != null && !forceReload) {
      return;
    }

    reset();

    try {
      _library = await PolicyBootstrapper.initLibrary(
        policyAssetPath: policyAssetPath ?? AppConstants.policyAssetPath,
      );
    } catch (error) {
      _initializationError = error;
      rethrow;
    }
  }

  /// Clears the current library and any stored initialization error.
  static void reset() {
    _library = null;
    _initializationError = null;
  }
}