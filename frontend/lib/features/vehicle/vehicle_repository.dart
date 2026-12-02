import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';

class VehicleRepository {
  const VehicleRepository({required this.apiClient, required this.localStore});

  final ApiClient apiClient;
  final LocalStore localStore;

  Future<List<dynamic>> fetchByOwner(String userId) async {
    try {
      final data = await apiClient.get('/vehicles/owner/$userId');
      final list = List<dynamic>.from(data);
      await localStore.cache('vehicles_$userId', list);
      return list;
    } catch (_) {
      final cached = await localStore.readCache('vehicles_$userId');
      return cached is List ? cached : <dynamic>[];
    }
  }

  Future<void> create({
    required String ownerId,
    required String frameNumber,
    required String brand,
    required String model,
    required int batteryHealth,
    DateTime? purchaseDate,
    DateTime? warrantyExpiry,
    int odometerKm = 0,
  }) async {
    await apiClient.post('/vehicles/', {
      'owner_id': ownerId,
      'frame_number': frameNumber.trim(),
      'vehicle_brand': brand,
      'vehicle_model': model,
      'battery_health': batteryHealth,
      'purchase_date': purchaseDate?.toIso8601String().split('T').first,
      'warranty_expiry': warrantyExpiry?.toIso8601String().split('T').first,
      'odometer_km': odometerKm,
    });
    await fetchByOwner(ownerId);
  }

  Future<List<dynamic>> fetchReminders(String ownerId) async {
    final data = await apiClient.get('/maintenance-reminders/user/$ownerId');
    return List<dynamic>.from(data);
  }

  Future<List<dynamic>> fetchServiceHistory(String vehicleId) async {
    final data = await apiClient.get('/appointments/vehicle/$vehicleId');
    return List<dynamic>.from(data);
  }

  Future<void> updateOdometer({
    required String vehicleId,
    required String ownerId,
    required int odometerKm,
  }) async {
    await apiClient.request(
      'PATCH',
      '/vehicles/$vehicleId/odometer',
      body: {'odometer_km': odometerKm},
    );
    await fetchByOwner(ownerId);
  }

  Future<void> createReminder({
    required String ownerId,
    required String vehicleId,
    required String title,
    DateTime? dueDate,
    int? dueOdometerKm,
  }) async {
    await apiClient.post('/maintenance-reminders', {
      'owner_id': ownerId,
      'vehicle_id': vehicleId,
      'title': title,
      'due_date': dueDate?.toIso8601String().split('T').first,
      'due_odometer_km': dueOdometerKm,
    });
  }

  Future<void> completeReminder({
    required String reminderId,
    required String ownerId,
  }) async {
    await apiClient.request(
      'PATCH',
      '/maintenance-reminders/$reminderId/complete?user_id=$ownerId',
    );
  }
}
