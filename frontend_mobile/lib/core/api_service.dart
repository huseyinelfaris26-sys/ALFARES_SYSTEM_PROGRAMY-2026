import 'dart:typed_data';
import 'package:dio/dio.dart';

class ApiService {
  ApiService({String? baseUrl})
      : _dio = Dio(BaseOptions(
          baseUrl: baseUrl ?? _defaultBaseUrl,
          connectTimeout: const Duration(seconds: 15),
          receiveTimeout: const Duration(seconds: 60),
        ));

  static const String _defaultBaseUrl =
      'http://10.0.2.2:8000/api/v1'; // Android emulator

  final Dio _dio;

  Future<Map<String, dynamic>> getWeather({
    required double latitude,
    required double longitude,
    int days = 7,
  }) async {
    final res = await _dio.post<Map<String, dynamic>>('/weather', data: {
      'latitude': latitude,
      'longitude': longitude,
      'days': days,
    });
    return res.data!;
  }

  Future<Map<String, dynamic>> calculateArea({
    required double lengthM,
    required double widthM,
    String shape = 'rectangle',
    double plantSpacingCm = 30,
    double rowSpacingCm = 70,
  }) async {
    final res = await _dio.post<Map<String, dynamic>>('/calculators/area', data: {
      'length_m': lengthM,
      'width_m': widthM,
      'shape': shape,
      'plant_spacing_cm': plantSpacingCm,
      'row_spacing_cm': rowSpacingCm,
    });
    return res.data!;
  }

  Future<Map<String, dynamic>> calculateAgri({
    required double areaDonums,
    required String cropType,
    int irrigationCycles = 3,
  }) async {
    final res = await _dio.post<Map<String, dynamic>>('/calculators/agri', data: {
      'area_donums': areaDonums,
      'crop_type': cropType,
      'irrigation_cycles_per_week': irrigationCycles,
    });
    return res.data!;
  }

  Future<Map<String, dynamic>> scanDisease({
    required Uint8List imageBytes,
    required String filename,
  }) async {
    final form = FormData.fromMap({
      'file': MultipartFile.fromBytes(imageBytes, filename: filename),
    });
    final res = await _dio.post<Map<String, dynamic>>(
      '/disease/scan', data: form,
    );
    return res.data!;
  }

  Future<Uint8List> generateQrPng(String content) async {
    final res = await _dio.post<List<int>>(
      '/qr/generate',
      data: {'content': content},
      options: Options(responseType: ResponseType.bytes),
    );
    return Uint8List.fromList(res.data!);
  }

  Future<Uint8List> generatePdfReport({
    required String farmName,
    required String crop,
    required double areaDonums,
    required String weatherSummary,
  }) async {
    final res = await _dio.post<List<int>>(
      '/reports/pdf',
      queryParameters: {
        'farm_name': farmName,
        'crop': crop,
        'area_donums': areaDonums,
        'weather_summary': weatherSummary,
      },
      options: Options(responseType: ResponseType.bytes),
    );
    return Uint8List.fromList(res.data!);
  }

  Future<void> sendTelemetry({
    required String deviceId,
    double? temperature,
    double? soilMoisture,
    double? humidity,
  }) async {
    await _dio.post('/iot/telemetry', data: {
      'device_id': deviceId,
      'temperature': temperature,
      'soil_moisture': soilMoisture,
      'humidity': humidity,
    });
  }

  Future<List<Map<String, dynamic>>> getLatestTelemetry({int limit = 20}) async {
    final res = await _dio.get<List<dynamic>>(
      '/iot/telemetry/latest',
      queryParameters: {'limit': limit},
    );
    return res.data!.cast<Map<String, dynamic>>();
  }
}
