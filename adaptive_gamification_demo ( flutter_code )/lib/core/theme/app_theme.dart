import 'package:flutter/material.dart';

import 'color_tokens.dart';

class AppTheme {
  /// Primary dark theme used by the demo application.
  static ThemeData dark() {
    final ThemeData base = ThemeData(
      brightness: Brightness.dark,
      useMaterial3: true,
    );

    return base.copyWith(
      scaffoldBackgroundColor: ColorTokens.background,
      colorScheme: base.colorScheme.copyWith(
        primary: ColorTokens.accent,
        secondary: ColorTokens.accentAlt,
        surface: ColorTokens.surface,
        onSurface: ColorTokens.textPrimary,
        error: ColorTokens.danger,
      ),
      appBarTheme: const AppBarTheme(
        backgroundColor: ColorTokens.background,
        foregroundColor: ColorTokens.textPrimary,
        elevation: 0,
        centerTitle: false,
      ),
      dividerColor: ColorTokens.divider,
      cardTheme: CardThemeData(
        color: ColorTokens.surface,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: ColorTokens.border),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: ColorTokens.accent,
          foregroundColor: ColorTokens.textPrimary,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: ColorTokens.textPrimary,
          side: const BorderSide(color: ColorTokens.border),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: ColorTokens.surfaceAlt,
        hintStyle: const TextStyle(color: ColorTokens.textMuted),
        labelStyle: const TextStyle(color: ColorTokens.textSecondary),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: ColorTokens.border),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(color: ColorTokens.border),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: const BorderSide(
            color: ColorTokens.accent,
            width: 1.2,
          ),
        ),
      ),
      textTheme: base.textTheme.copyWith(
        titleLarge: const TextStyle(
          color: ColorTokens.textPrimary,
          fontWeight: FontWeight.w700,
        ),
        titleMedium: const TextStyle(
          color: ColorTokens.textPrimary,
          fontWeight: FontWeight.w600,
        ),
        bodyMedium: const TextStyle(
          color: ColorTokens.textPrimary,
        ),
        bodySmall: const TextStyle(
          color: ColorTokens.textSecondary,
        ),
      ),
    );
  }
}