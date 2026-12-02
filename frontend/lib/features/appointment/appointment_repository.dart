import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';

class AppointmentRepository {
  const AppointmentRepository({
    required this.apiClient,
    required this.localStore,
  });

  final ApiClient apiClient;
  final LocalStore localStore;

  Future<List<dynamic>> fetchByUser(String userId) async {
    try {
      final data = await apiClient.get('/appointments/user/$userId');
      final list = List<dynamic>.from(data);
      await localStore.cache('appointments_$userId', list);
      return list;
    } catch (_) {
      final cached = await localStore.readCache('appointments_$userId');
      return cached is List ? cached : <dynamic>[];
    }
  }

  Future<List<dynamic>> fetchStores() async {
    final data = await apiClient.get(
      '/stores/active?city=${Uri.encodeQueryComponent('Hồ Chí Minh')}',
    );
    return List<dynamic>.from(data);
  }

  Future<List<dynamic>> fetchVehicles(String userId) async {
    final data = await apiClient.get('/vehicles/owner/$userId');
    return List<dynamic>.from(data);
  }

  Future<Map<String, dynamic>> fetchDetails(String appointmentId) async {
    final data = await apiClient.get('/appointments/$appointmentId');
    return Map<String, dynamic>.from(data as Map);
  }

  Future<Map<String, dynamic>> fetchVehicle(String vehicleId) async {
    final data = await apiClient.get('/vehicles/$vehicleId');
    return Map<String, dynamic>.from(data as Map);
  }

  Future<Map<String, dynamic>> fetchStore(String storeId) async {
    final data = await apiClient.get('/stores/$storeId');
    return Map<String, dynamic>.from(data as Map);
  }

  Future<void> create({
    required String userId,
    required String storeId,
    required String vehicleId,
    required DateTime scheduleTime,
    required String serviceType,
    required int? odometerKm,
    required String notes,
  }) async {
    await apiClient.post('/appointments/$userId', {
      'store_id': storeId,
      'vehicle_id': vehicleId,
      'schedule_time': scheduleTime.toUtc().toIso8601String(),
      'service_type': serviceType,
      'odometer_km': odometerKm,
      'notes': notes.trim().isEmpty ? null : notes.trim(),
    });
    await fetchByUser(userId);
  }

  Future<dynamic> decideQuote({
    required String appointmentId,
    required bool approved,
  }) async {
    return apiClient.post('/appointments/$appointmentId/quote/decision', {
      'approved': approved,
    });
  }

  Future<dynamic> fetchInvoice(String appointmentId) =>
      apiClient.get('/invoices/appointment/$appointmentId');

  Future<dynamic> fetchInvoicePayment(String appointmentId) =>
      apiClient.get('/invoices/appointment/$appointmentId/payment');

  Future<dynamic> chooseInvoicePayment({
    required String appointmentId,
    required String paymentMethod,
  }) => apiClient.post('/invoices/appointment/$appointmentId/payment', {
    'payment_method': paymentMethod,
  });

  Future<dynamic> settleTestPayment(String appointmentId) =>
      apiClient.post('/invoices/appointment/$appointmentId/test/settle', {});

  Future<List<dynamic>> fetchEvidence(String appointmentId) async {
    final data = await apiClient.get(
      '/repair-evidences/appointment/$appointmentId',
    );
    return List<dynamic>.from(data);
  }
}
