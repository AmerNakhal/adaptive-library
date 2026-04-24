import 'package:flutter/cupertino.dart';
import 'package:flutter/services.dart';

/// Local data source responsible for loading exported policy artifacts
/// from Flutter assets.
class LocalPolicySource {
  final AssetBundle _bundle;

  LocalPolicySource({
    AssetBundle? bundle,
  }) : _bundle = bundle ?? rootBundle;

  /// Loads the policy JSON string from a local asset path.
  ///
  /// Throws a [FlutterError] with additional context if loading fails.
  Future<String> loadPolicy(String assetPath) async {
    try {
      return await _bundle.loadString(assetPath);
    } catch (error) {
      throw FlutterError(
        'Failed to load adaptive policy asset: $assetPath\n$error',
      );
    }
  }
}