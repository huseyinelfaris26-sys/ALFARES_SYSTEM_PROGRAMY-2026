import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import '../../core/api_service.dart';

class WeatherScreen extends StatefulWidget {
  const WeatherScreen({super.key});

  @override
  State<WeatherScreen> createState() => _WeatherScreenState();
}

class _WeatherScreenState extends State<WeatherScreen> {
  final ApiService _api = ApiService();
  Map<String, dynamic>? _data;
  bool _loading = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      double lat = 33.5138, lon = 36.2765;
      final perm = await Geolocator.checkPermission();
      if (perm == LocationPermission.denied) {
        await Geolocator.requestPermission();
      }
      final enabled = await Geolocator.isLocationServiceEnabled();
      if (enabled) {
        final pos = await Geolocator.getCurrentPosition(
          locationSettings: const LocationSettings(accuracy: LocationAccuracy.medium),
        );
        lat = pos.latitude;
        lon = pos.longitude;
      }
      final data = await _api.getWeather(latitude: lat, longitude: lon, days: 7);
      if (mounted) setState(() => _data = data);
    } catch (e) {
      if (mounted) setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('توقعات الطقس')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text('خطأ: $_error', textAlign: TextAlign.center),
                      const SizedBox(height: 12),
                      ElevatedButton(onPressed: _load, child: const Text('إعادة المحاولة')),
                    ],
                  ),
                )
              : _buildContent(),
    );
  }

  Widget _buildContent() {
    final current = _data!['current'] as Map<String, dynamic>;
    final daily = _data!['daily'] as Map<String, dynamic>;
    final dates = (daily['dates'] as List).cast<String>();
    final tmax = (daily['temperature_max'] as List).cast<num>();
    final tmin = (daily['temperature_min'] as List).cast<num>();

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                Text('الحالة الآن',
                    style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: 12),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    _stat(Icons.thermostat, '${current['temperature_2m']}°C', 'الحرارة'),
                    _stat(Icons.water_drop, '${current['relative_humidity_2m']}%', 'الرطوبة'),
                    _stat(Icons.air, '${current['wind_speed_10m']} km/h', 'الرياح'),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('7 أيام القادمة',
                    style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: 12),
                ...List.generate(dates.length, (i) {
                  return ListTile(
                    dense: true,
                    leading: const Icon(Icons.wb_sunny_outlined),
                    title: Text(dates[i]),
                    subtitle: Text(
                      'الصغرى ${tmin[i]}° / العظمى ${tmax[i]}°',
                    ),
                  );
                }),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _stat(IconData icon, String value, String label) => Column(
        children: [
          Icon(icon, size: 32),
          const SizedBox(height: 4),
          Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
          Text(label, style: const TextStyle(fontSize: 12)),
        ],
      );
}
