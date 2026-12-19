import 'dart:convert';
import 'package:http/http.dart' as http;

class WeatherData {
  final String city;
  final double temperature;
  final int humidity;
  final double windSpeed;
  final String condition;
  final String advice;

  WeatherData({
    required this.city,
    required this.temperature,
    required this.humidity,
    required this.windSpeed,
    required this.condition,
    required this.advice,
  });

  factory WeatherData.fromJson(Map<String, dynamic> json) {
    return WeatherData(
      city: (json['city'] ?? 'الرقة').toString(),
      temperature: (json['temperature'] as num?)?.toDouble() ?? 0.0,
      humidity: (json['humidity'] as num?)?.toInt() ?? 0,
      windSpeed: (json['wind_speed'] as num?)?.toDouble() ?? 0.0,
      condition: (json['condition'] ?? 'صحو').toString(),
      advice: (json['advice'] ?? 'الأجواء مناسبة للعمل الزراعي.').toString(),
    );
  }
}

class ApiService {
  // عدّل الرابط إلى عنوان الخادم الفعلي (Backend FastAPI/Flask)
  static const String baseUrl = 'http://10.0.2.2:8000/api';

  static Future<WeatherData> fetchWeather({String city = 'الرقة'}) async {
    final uri = Uri.parse('$baseUrl/weather?city=${Uri.encodeComponent(city)}');

    try {
      final response = await http.get(uri).timeout(const Duration(seconds: 8));
      if (response.statusCode == 200) {
        final Map<String, dynamic> data = jsonDecode(response.body);
        return WeatherData.fromJson(data);
      }
    } catch (_) {
      // في حال عدم توفر الخادم حالياً نرجع بيانات افتراضية حتى لا يتوقف التطبيق
    }

    return WeatherData(
      city: city,
      temperature: 24.5,
      humidity: 38,
      windSpeed: 12.0,
      condition: 'صحو ومعتدل',
      advice: 'الظروف ممتازة للري الصباحي أو تشغيل الطائرة المسيّرة.',
    );
  }

  static Future<bool> sendCommand(String target, String command) async {
    final uri = Uri.parse('$baseUrl/mqtt/command');
    try {
      final response = await http
          .post(
            uri,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'target': target, 'command': command}),
          )
          .timeout(const Duration(seconds: 6));
      return response.statusCode == 200 || response.statusCode == 201;
    } catch (_) {
      return false;
    }
  }
}
