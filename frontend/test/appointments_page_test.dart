import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';
import 'package:frontend/features/appointment/appointment_repository.dart';
import 'package:frontend/features/appointment/appointments_page.dart';

class _FakeAppointmentRepository extends AppointmentRepository {
  _FakeAppointmentRepository()
    : super(apiClient: ApiClient('http://localhost'), localStore: LocalStore());

  @override
  Future<List<dynamic>> fetchByUser(String userId) async => [];

  @override
  Future<List<dynamic>> fetchStores() async => [
    {
      'id': 'store-1',
      'brand': 'Đa hãng',
      'store_name': 'EV Care · Quận 1',
      'address': 'Khu vực Bến Thành, Quận 1, TP. Hồ Chí Minh',
    },
    {
      'id': 'store-2',
      'brand': 'Đa hãng',
      'store_name': 'EV Care · Quận 3',
      'address': 'Khu vực Võ Thị Sáu, Quận 3, TP. Hồ Chí Minh',
    },
  ];

  @override
  Future<List<dynamic>> fetchVehicles(String userId) async => [
    {
      'id': 'vehicle-1',
      'vehicle_brand': 'Dat Bike',
      'vehicle_model': 'Quantum S',
      'frame_number': 'TEST-001',
    },
  ];
}

void main() {
  testWidgets('booking form fits a phone screen and option sheets work', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(390, 640);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      _testApp(
        home: Scaffold(
          body: AppointmentsPage(
            userId: 'customer-1',
            repository: _FakeAppointmentRepository(),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Đặt lịch bảo dưỡng'));
    await tester.pumpAndSettle();

    await tester.tap(find.byIcon(Icons.calendar_today));
    await tester.pumpAndSettle();
    expect(find.byType(DatePickerDialog), findsOneWidget);
    expect(tester.takeException(), isNull);
    Navigator.of(tester.element(find.byType(DatePickerDialog))).pop();
    await tester.pumpAndSettle();

    await tester.tap(find.byIcon(Icons.schedule));
    await tester.pumpAndSettle();
    expect(find.byType(TimePickerDialog), findsOneWidget);
    expect(tester.takeException(), isNull);
    Navigator.of(tester.element(find.byType(TimePickerDialog))).pop();
    await tester.pumpAndSettle();

    expect(find.byKey(const ValueKey('booking-picker-Xe')), findsOneWidget);
    expect(
      find.byKey(const ValueKey('booking-picker-Cửa hàng')),
      findsOneWidget,
    );
    expect(tester.takeException(), isNull);

    await tester.tap(find.byKey(const ValueKey('booking-picker-Cửa hàng')));
    await tester.pumpAndSettle();
    expect(find.text('Chọn trung tâm TP. Hồ Chí Minh'), findsOneWidget);
    await tester.tap(find.text('EV Care · Quận 3'));
    await tester.pumpAndSettle();

    expect(find.textContaining('EV Care · Quận 3'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('booking dialog avoids layout errors when keyboard is open', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(390, 640);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      _testApp(
        home: Scaffold(
          body: AppointmentsPage(
            userId: 'customer-1',
            repository: _FakeAppointmentRepository(),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Đặt lịch bảo dưỡng'));
    await tester.pumpAndSettle();

    tester.view.viewInsets = const FakeViewPadding(bottom: 260);
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
  });
}

MaterialApp _testApp({required Widget home}) => MaterialApp(
  locale: const Locale('vi'),
  supportedLocales: const [Locale('vi'), Locale('en')],
  localizationsDelegates: const [
    GlobalMaterialLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
  ],
  home: home,
);
