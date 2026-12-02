import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';

class PartRepository {
  const PartRepository({required this.apiClient, required this.localStore});

  final ApiClient apiClient;
  final LocalStore localStore;

  Future<List<dynamic>> fetchAll() async {
    try {
      final data = await apiClient.get('/parts/');
      final list = List<dynamic>.from(data);
      await localStore.cache('parts', list);
      return list;
    } catch (_) {
      final cached = await localStore.readCache('parts');
      if (cached is List && cached.isNotEmpty) return cached;
      rethrow;
    }
  }

  Future<Map<String, dynamic>> fetchReviews(String partId) async {
    final data = await apiClient.get('/parts/$partId/reviews');
    return Map<String, dynamic>.from(data as Map);
  }

  Future<Map<String, dynamic>> saveReview({
    required String partId,
    required int rating,
    required String comment,
  }) async {
    final data = await apiClient.post('/parts/$partId/reviews', {
      'rating': rating,
      'comment': comment.trim(),
    });
    return Map<String, dynamic>.from(data as Map);
  }
}
