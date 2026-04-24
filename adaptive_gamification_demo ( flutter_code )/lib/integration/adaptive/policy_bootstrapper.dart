import 'package:adaptive_gamification/adaptive_gamification.dart';
import 'package:flutter/services.dart' show AssetBundle, rootBundle;

/// Responsible for bootstrapping the adaptive gamification library from an
/// exported policy asset.
///
/// This keeps policy-loading logic isolated from UI code and provides a single
/// place to customize future policy-loading behavior.
class PolicyBootstrapper {
  /// Default fallback policy asset path used when none is provided explicitly.
  static const String defaultPolicyAssetPath =
      'assets/policies/adaptive_policy.json';

  /// Initializes and returns a ready-to-use [AdaptiveGamificationLibrary].
  ///
  /// The library loads the exported adaptive policy from the provided asset path
  /// and becomes ready for deterministic adaptive decision execution.
  static Future<AdaptiveGamificationLibrary> initLibrary({
    String policyAssetPath = defaultPolicyAssetPath,
    AssetBundle? bundle,
  }) async {
    final effectiveBundle = bundle ?? rootBundle;
    final jsonString = await effectiveBundle.loadString(policyAssetPath);

    final library = AdaptiveGamificationLibrary(
      config: const LibraryConfig(
        diagnostics: DiagnosticsConfig(
          enableRuntimeDiagnostics: true,
          enableDecisionTraces: true,
          enableExecutionTraces: true,
          enableAnalyticsSnapshots: true,
        ),
      ),
    );

    library.initializeFromJsonString(jsonString);
    return library;
  }
}