import 'package:flutter/material.dart';
import 'features/dashboard/dashboard_screen.dart';

void main() {
  runApp(const AlFaresApp());
}

class AlFaresApp extends StatelessWidget {
  const AlFaresApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'الفارس للزراعة الذكية',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF2E7D32),
          brightness: Brightness.light,
        ),
      ),
      home: const DashboardScreen(),
    );
  }
}
