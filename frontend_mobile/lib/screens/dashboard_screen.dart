import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../theme/theme.dart';
import '../widgets/module_card.dart';
import 'weather_screen.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  void _showStatus(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('نظام الفارس للزراعة الذكية'),
        ),
        body: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Card(
                color: AppTheme.secondaryGreen,
                child: const ListTile(
                  leading: Icon(Icons.eco, color: Colors.white, size: 34),
                  title: Text(
                    'لوحة التحكم الرئيسية',
                    style: TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  subtitle: Text(
                    'مراقبة الحقل، الطقس، الروبوت والدرون عبر MQTT',
                    style: TextStyle(color: Colors.white70),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              Expanded(
                child: GridView.count(
                  crossAxisCount: 2,
                  crossAxisSpacing: 12,
                  mainAxisSpacing: 12,
                  children: [
                    ModuleCard(
                      title: 'حالة الطقس',
                      subtitle: 'توقعات الحرارة والرياح والتوصيات',
                      icon: Icons.wb_sunny_outlined,
                      color: AppTheme.accentAmber,
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => const WeatherScreen(),
                          ),
                        );
                      },
                    ),
                    ModuleCard(
                      title: 'الروبوت الزراعي',
                      subtitle: 'إرسال أوامر التشغيل والمتابعة',
                      icon: Icons.smart_toy_outlined,
                      color: AppTheme.primaryGreen,
                      onTap: () async {
                        final ok = await ApiService.sendCommand(
                          'robot',
                          'status',
                        );
                        if (context.mounted) {
                          _showStatus(
                            context,
                            ok
                                ? 'تم إرسال الأمر إلى الروبوت'
                                : 'تعذّر الاتصال بالروبوت حالياً',
                          );
                        }
                      },
                    ),
                    ModuleCard(
                      title: 'الطائرة المسيّرة',
                      subtitle: 'إدارة مهام الرش والمسح الجوي',
                      icon: Icons.flight_takeoff,
                      color: const Color(0xFF1565C0),
                      onTap: () async {
                        final ok = await ApiService.sendCommand(
                          'drone',
                          'check',
                        );
                        if (context.mounted) {
                          _showStatus(
                            context,
                            ok
                                ? 'تم إرسال أمر فحص الدرون'
                                : 'تعذّر الاتصال بالدرون حالياً',
                          );
                        }
                      },
                    ),
                    ModuleCard(
                      title: 'صور الأقمار الصناعية',
                      subtitle: 'تحليل نمو المحاصيل عن بُعد',
                      icon: Icons.satellite_alt_outlined,
                      color: const Color(0xFF6A1B9A),
                      onTap: () {
                        _showStatus(
                          context,
                          'سيتم ربط وحدة الأقمار الصناعية قريباً',
                        );
                      },
                    ),
                    ModuleCard(
                      title: 'الحاسبة الزراعية',
                      subtitle: 'حساب البذور والأسمدة ومياه الري',
                      icon: Icons.calculate_outlined,
                      color: const Color(0xFF00695C),
                      onTap: () {
                        _showStatus(
                          context,
                          'افتح الحاسبة الزراعية لإدخال المساحة',
                        );
                      },
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
