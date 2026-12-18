import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../theme/theme.dart';

class WeatherScreen extends StatefulWidget {
  const WeatherScreen({super.key});

  @override
  State<WeatherScreen> createState() => _WeatherScreenState();
}

class _WeatherScreenState extends State<WeatherScreen> {
  late Future<WeatherData> _weatherFuture;
  String _selectedCity = 'الرقة';
  final List<String> _cities = const ['الرقة', 'تل أبيض', 'الحسكة', 'دير الزور'];

  @override
  void initState() {
    super.initState();
    _weatherFuture = ApiService.fetchWeather(city: _selectedCity);
  }

  void _refreshWeather(String city) {
    setState(() {
      _selectedCity = city;
      _weatherFuture = ApiService.fetchWeather(city: city);
    });
  }

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('حالة الطقس الزراعية'),
          actions: [
            IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: () => _refreshWeather(_selectedCity),
              tooltip: 'تحديث',
            ),
          ],
        ),
        body: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              DropdownButtonFormField<String>(
                initialValue: _selectedCity,
                decoration: InputDecoration(
                  labelText: 'اختر المنطقة',
                  filled: true,
                  fillColor: Colors.white,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                items: _cities
                    .map((c) => DropdownMenuItem(value: c, child: Text(c)))
                    .toList(),
                onChanged: (value) {
                  if (value != null) _refreshWeather(value);
                },
              ),
              const SizedBox(height: 20),
              Expanded(
                child: FutureBuilder<WeatherData>(
                  future: _weatherFuture,
                  builder: (context, snapshot) {
                    if (snapshot.connectionState == ConnectionState.waiting) {
                      return const Center(child: CircularProgressIndicator());
                    }
                    if (!snapshot.hasData) {
                      return const Center(
                        child: Text('تعذّر تحميل بيانات الطقس حالياً.'),
                      );
                    }

                    final weather = snapshot.data!;
                    return ListView(
                      children: [
                        Card(
                          color: AppTheme.primaryGreen,
                          child: Padding(
                            padding: const EdgeInsets.all(24),
                            child: Column(
                              children: [
                                const Icon(
                                  Icons.wb_sunny_rounded,
                                  size: 56,
                                  color: AppTheme.accentAmber,
                                ),
                                const SizedBox(height: 12),
                                Text(
                                  '${weather.temperature.toStringAsFixed(1)} °C',
                                  style: const TextStyle(
                                    fontSize: 40,
                                    fontWeight: FontWeight.bold,
                                    color: Colors.white,
                                  ),
                                ),
                                const SizedBox(height: 6),
                                Text(
                                  '${weather.city} — ${weather.condition}',
                                  style: const TextStyle(
                                    fontSize: 16,
                                    color: Colors.white70,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                        const SizedBox(height: 16),
                        Row(
                          children: [
                            Expanded(
                              child: _InfoTile(
                                label: 'الرطوبة',
                                value: '${weather.humidity}%',
                                icon: Icons.water_drop_outlined,
                              ),
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: _InfoTile(
                                label: 'سرعة الرياح',
                                value: '${weather.windSpeed} كم/س',
                                icon: Icons.air,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 16),
                        Card(
                          child: ListTile(
                            leading: const Icon(
                              Icons.agriculture,
                              color: AppTheme.secondaryGreen,
                            ),
                            title: const Text('توصية زراعية'),
                            subtitle: Text(weather.advice),
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _InfoTile extends StatelessWidget {
  final String label;
  final String value;
  final IconData icon;

  const _InfoTile({
    required this.label,
    required this.value,
    required this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Icon(icon, color: AppTheme.secondaryGreen, size: 28),
            const SizedBox(height: 8),
            Text(label, style: Theme.of(context).textTheme.bodySmall),
            const SizedBox(height: 4),
            Text(value, style: Theme.of(context).textTheme.titleMedium),
          ],
        ),
      ),
    );
  }
}
