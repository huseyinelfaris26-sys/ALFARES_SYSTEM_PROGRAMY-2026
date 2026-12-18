import 'package:flutter/material.dart';

class AppTheme {
  static const Color seed = Color(0xFF2E7D32);

  static ThemeData light() => ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(seedColor: seed),
        fontFamily: 'Tahoma',
      );

  static ThemeData dark() => ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        colorScheme: ColorScheme.fromSeed(
          seedColor: seed, brightness: Brightness.dark,
        ),
        fontFamily: 'Tahoma',
      );
}
