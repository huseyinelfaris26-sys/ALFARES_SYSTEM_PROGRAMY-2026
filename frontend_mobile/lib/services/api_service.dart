import 'dart:typed_data';
import 'package:dio/dio.dart';

class ApiService {
  ApiService({String? baseUrl})
      : _dio = Dio(
          BaseOptions(
            baseUrl: baseUrl ?? 'http://10.0.2.2:8000/api/v1',
            connectTimeout: const Duration(seconds: 15),
            receiveTimeout: const Duration(seconds: 30),
          ),
        );

  final Dio _dio;

  Future<Map<String, dynamic>> getWeather({
    required double latitude,
    required double longitude,
    int days = 7,
  }) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/weather',
      data: {
        'latitude': latitude,
        'longitude': longitude,
        'days': days,
      },
    );
    return response.data!;
  }

  Future<Map<String, dynamic>> calculateArea({
    required double lengthM,
    required double widthM,
    double plantSpacingCm = 30,
    double rowSpacingCm = 70,
  }) async {
    final response = await _dio.post<Map<String, dynamic>>(
      '/calculators/area',
      data: {
        'length_m': lengthM,
        'width_m': widthM,
        'plant_spacing_cm': plantSpacingCm,
        'row_spacing_cm': rowSpacingCm,
      },
    );
    return response.data!;
  }

  Future<Map<String, dynamic>> scanDisease({
    required Uint8List imageBytes,
    required String filename,
  }) async {
    final formData = FormData.fromMap({
      'file': MultipartFile.fromBytes(imageBytes, filename: filename),
    });
    final response = await _dio.post<Map<String, dynamic>>(
      '/disease/scan',
      data: formData,
    );
    return response.data!;
  }

  Future<Uint8List> generateQrPng(String content) async {
    final response = await _dio.post<List<int>>(
      '/qr/generate',
      data: {'content': content},
      options: Options(responseType: ResponseType.bytes),
    );
    return Uint8List.fromList(response.data!);
  }
}
