import 'package:flutter/material.dart';
import '../../core/api_service.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final ApiService _api = ApiService();
  Map<String, dynamic>? _weather;
  bool _loading = false;

  Future<void> _loadWeather() async {
    setState(() => _loading = true);
    try {
      final data = await _api.getWeather(latitude: 33.5138, longitude: 36.2765);
      setState(() => _weather = data);
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('تعذر جلب الطقس: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final current = _weather?['current'] as Map<String, dynamic>?;

    return Scaffold(
      appBar: AppBar(
        title: const Text('النظام الذكي للفارس للزراعة'),
        centerTitle: true,
      ),
      body: RefreshIndicator(
        onRefresh: _loadWeather,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'نظرة عامة على المزرعة',
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 12),
                    if (_loading)
                      const LinearProgressIndicator()
                    else if (current != null)
                      Text(
                        'الحرارة: ${current['temperature_2m']}°C | '
                        'الرطوبة: ${current['relative_humidity_2m']}%',
                        style: const TextStyle(fontSize: 16),
                      )
                    else
                      const Text('اسحب للأسفل لتحديث حالة الطقس'),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            GridView.count(
              crossAxisCount: 2,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: 12,
              crossAxisSpacing: 12,
              children: const [
                _ModuleCard(
                  icon: Icons.camera_alt_outlined,
                  title: 'التشخيص بالكاميرا',
                  subtitle: 'فحص أمراض النباتات',
                ),
                _ModuleCard(
                  icon: Icons.cloud_outlined,
                  title: 'الطقس والمساحة',
                  subtitle: 'توقعات دقيقة وحساب المساحات',
                ),
                _ModuleCard(
                  icon: Icons.qr_code_2,
                  title: 'رمز QR',
                  subtitle: 'قراءة بيانات الحقول والمعدات',
                ),
                _ModuleCard(
                  icon: Icons.picture_as_pdf_outlined,
                  title: 'تقارير PDF',
                  subtitle: 'تقارير زراعية عربية',
                ),
                _ModuleCard(
                  icon: Icons.calculate_outlined,
                  title: 'الحاسبات الزراعية',
                  subtitle: 'بذور، أسمدة، واحتياج مائي',
                ),
                _ModuleCard(
                  icon: Icons.sensors,
                  title: 'إنترنت الأشياء',
                  subtitle: 'ربط أجهزة MQTT',
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _ModuleCard extends StatelessWidget {
  const _ModuleCard({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    return Card(
      elevation: 0,
      color: colorScheme.surfaceContainerHighest,
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 36, color: colorScheme.primary),
            const SizedBox(height: 8),
            Text(
              title,
              textAlign: TextAlign.center,
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 4),
            Text(
              subtitle,
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 12, color: colorScheme.outline),
            ),
          ],
        ),
      ),
    );
  }
}
