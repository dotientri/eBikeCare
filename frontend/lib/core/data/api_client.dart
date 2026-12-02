import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'package:shared_preferences/shared_preferences.dart';

class ApiClient {
  ApiClient(this.baseUrl);

  final String baseUrl;
  final http.Client _client = http.Client();

  Future<dynamic> request(String method, String path, {Object? body}) async {
    try {
      final request = http.Request(method, Uri.parse('$baseUrl$path'))
        ..headers['Content-Type'] = 'application/json';

      final preferences = await SharedPreferences.getInstance();
      final token = preferences.getString('access_token');
      if (token != null && token.isNotEmpty) {
        request.headers['Authorization'] = 'Bearer $token';
      }

      if (body != null) {
        request.body = jsonEncode(body);
      }

      final response = await _client.send(request);
      final text = await response.stream.bytesToString();
      final decoded = text.isEmpty ? null : jsonDecode(text);

      if (response.statusCode < 200 || response.statusCode >= 300) {
        final message = decoded is Map
            ? (decoded['error'] is Map
                  ? decoded['error']['message']
                  : decoded['detail'])
            : null;
        throw ApiException(
          response.statusCode,
          message?.toString() ?? 'Request failed',
        );
      }

      if (decoded is Map && decoded.containsKey('data')) {
        return decoded['data'];
      }
      return decoded;
    } on http.ClientException {
      throw Exception('Cannot connect to the server');
    }
  }

  Future<dynamic> get(String path) => request('GET', path);

  Future<dynamic> post(String path, Map<String, dynamic> body) =>
      request('POST', path, body: body);

  Future<dynamic> uploadFile(
    String path, {
    required Map<String, String> fields,
    required List<int> bytes,
    required String fileName,
    required String mimeType,
  }) async {
    try {
      final request = http.MultipartRequest('POST', Uri.parse('$baseUrl$path'))
        ..fields.addAll(fields);

      final preferences = await SharedPreferences.getInstance();
      final token = preferences.getString('access_token');
      if (token != null && token.isNotEmpty) {
        request.headers['Authorization'] = 'Bearer $token';
      }

      request.files.add(
        http.MultipartFile.fromBytes(
          'image',
          bytes,
          filename: fileName,
          contentType: MediaType.parse(mimeType),
        ),
      );

      final response = await _client.send(request);
      final text = await response.stream.bytesToString();
      final decoded = text.isEmpty ? null : jsonDecode(text);

      if (response.statusCode < 200 || response.statusCode >= 300) {
        final message = decoded is Map
            ? (decoded['error'] is Map
                  ? decoded['error']['message']
                  : decoded['detail'])
            : null;
        throw ApiException(
          response.statusCode,
          message?.toString() ?? 'Upload failed',
        );
      }

      if (decoded is Map && decoded.containsKey('data')) {
        return decoded['data'];
      }
      return decoded;
    } on http.ClientException {
      throw Exception('Cannot connect to the server');
    }
  }
}

class ApiException implements Exception {
  const ApiException(this.statusCode, this.message);

  final int statusCode;
  final String message;

  @override
  String toString() => message;
}
