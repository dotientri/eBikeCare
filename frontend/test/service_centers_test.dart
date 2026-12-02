import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/features/store/service_centers_page.dart';

class _RecordingApiClient extends ApiClient {
  _RecordingApiClient([this.centers = const <dynamic>[]])
    : super('http://localhost');

  String? requestedPath;
  final List<dynamic> centers;

  @override
  Future<dynamic> get(String path) async {
    requestedPath = path;
    return centers;
  }
}

void main() {
  testWidgets('loads only Ho Chi Minh City service centers', (tester) async {
    final apiClient = _RecordingApiClient();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: ServiceCentersPage(apiClient: apiClient)),
      ),
    );
    await tester.pump();

    expect(apiClient.requestedPath, isNotNull);
    final requestUri = Uri.parse('http://localhost${apiClient.requestedPath}');
    expect(requestUri.path, '/stores/active');
    expect(requestUri.queryParameters['city'], 'Hồ Chí Minh');
  });

  test('street and area coordinates are shown as map pins', () {
    final streetCenter = ServiceCenter.fromJson({
      'brand': 'Dat Bike',
      'store_name': 'Dat Bike Store',
      'address': 'Ho Chi Minh City',
      'location_precision': 'street',
      'map_url': 'https://maps.google.com/',
      'latitude': 10.77,
      'longitude': 106.69,
    });
    final cityCenter = ServiceCenter.fromJson({
      'brand': 'Dat Bike',
      'store_name': 'Dat Bike Store',
      'address': 'Ho Chi Minh City',
      'location_precision': 'city',
      'map_url': 'https://maps.google.com/',
      'latitude': 10.77,
      'longitude': 106.69,
    });
    final areaCenter = ServiceCenter.fromJson({
      'brand': 'Đa hãng',
      'store_name': 'EV Care · Quận 1',
      'address': 'Khu vực Bến Thành, Quận 1, TP. Hồ Chí Minh (vị trí mẫu)',
      'location_precision': 'area',
      'map_url': 'https://maps.google.com/',
      'latitude': 10.77,
      'longitude': 106.69,
    });

    expect(streetCenter.isMappable, isTrue);
    expect(cityCenter.isMappable, isFalse);
    expect(areaCenter.isMappable, isTrue);
    expect(areaCenter.area, 'Quận 1');
  });

  testWidgets('renders area-level branches as map pins', (tester) async {
    final apiClient = _RecordingApiClient([
      {
        'brand': 'Đa hãng',
        'store_name': 'EV Care · Quận 1',
        'address': 'Khu vực Bến Thành, Quận 1, TP. Hồ Chí Minh (vị trí mẫu)',
        'location_precision': 'area',
        'map_url': 'https://maps.google.com/',
        'latitude': 10.77,
        'longitude': 106.69,
      },
    ]);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: ServiceCentersPage(apiClient: apiClient)),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text('1 điểm · 1 ghim'), findsOneWidget);
  });
}
