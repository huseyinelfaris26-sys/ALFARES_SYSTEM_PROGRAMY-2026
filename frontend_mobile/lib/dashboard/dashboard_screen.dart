import 'package:flutter/material.dart';
import '../../core/api_service.dart';
import '../../widgets/module_card.dart';
import '../weather/weather_screen.dart';
import '../disease/disease_scan_screen.dart';
import '../calculators/area_calculator_screen.dart';
import '../calculators/agri_calculator_screen.dart';
import '../qr/qr_generate_screen.dart';
import '../qr/qr_scan_screen.dart';
import '../reports/pdf_report_screen.dart';
import '../iot/iot_screen.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final ApiService _api = ApiService();
  Map<String, dynamic>? _weather;
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    _loadWeather();
  }

  Future<void> _loadWeather() async {
    setState(() => _loading = true);
    try {
      final data = await _api.getWeather(latitude: 33.5138, longitude: 36.2765);
      if (mounted) setState(() => _weather = data);
    } catch (_) {
      // صامت
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _go(Widget screen) =>
      Navigator.push(context, MaterialPageRoute(builder: (_) => screen));

  @override
  Widget build(BuildContext context) {
    final current = _weather?['current'] as Map<String, dynamic>?;
    return Scaffold(
      appBar: AppBar(
        title: const Text('الفارس للزراعة الذكية'),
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
                    const Text('نظرة عامة على المزرعة',
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                    const SizedBox(height: 12),
                    if (_loading)
                      const LinearProgressIndicator()
                    else if (current != null)
                      Row(
                        children: [
                          const Icon(Icons.thermostat, color: Colors.redAccent),
                          Text(' ${current['temperature_2m']}°C   '),
                          const Icon(Icons.water_drop, color: Colors.blue),
                          Text(' ${current['relative_humidity_2m']}%'),
                          const Spacer(),
                          const Icon(Icons.air, color: Colors.teal),
                          Text(' ${current['wind_speed_10m']} km/h'),
                        ],
                      )
                    else
                      const Text('اسحب للأسفل لتحديث الطقس'),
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
              childAspectRatio: 0.95,
              children: [
                ModuleCard(
                  icon: Icons.camera_alt_outlined,
                  title: 'التشخيص بالكاميرا',
                  subtitle: 'فحص أمراض النباتات',
                  onTap: () => _go(const DiseaseScanScreen()),
                ),
                ModuleCard(
                  icon: Icons.cloud_outlined,
                  title: 'الطقس والمساحة',
                  subtitle: 'توقعات دقيقة',
                  onTap: () => _go(const WeatherScreen()),
                ),
                ModuleCard(
                  icon: Icons.calculate_outlined,
                  title: 'حاسبة المساحة',
                  subtitle: 'متر، دونم، نباتات',
                  onTap: () => _go(const AreaCalculatorScreen()),
                ),
                ModuleCard(
                  icon: Icons.agriculture,
                  title: 'الحاسبة الزراعية',
                  subtitle: 'بذور، أسمدة، ماء',
                  onTap: () => _go(const AgriCalculatorScreen()),
                ),
                ModuleCard(
                  icon: Icons.qr_code_2,
                  title: 'توليد QR',
                  subtitle: 'رموز الحقول والمعدات',
                  onTap: () => _go(const QrGenerateScreen()),
                ),
                ModuleCard(
                  icon: Icons.qr_code_scanner,
                  title: 'مسح QR',
                  subtitle: 'قراءة الرموز',
                  onTap: () => _go(const QrScanScreen()),
                ),
                ModuleCard(
                  icon: Icons.picture_as_pdf_outlined,
                  title: 'تقارير PDF',
                  subtitle: 'تقارير عربية',
                  onTap: () => _go(const PdfReportScreen()),
                ),
                ModuleCard(
                  icon: Icons.sensors,
                  title: 'إنترنت الأشياء',
                  subtitle: 'قراءات الحساسات',
                  onTap: () => _go(const IotScreen()),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
