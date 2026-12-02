import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:frontend/features/auth/user_role.dart';

class AuthRepository {
  const AuthRepository({required this.apiClient, required this.localStore});

  final ApiClient apiClient;
  final LocalStore localStore;

  Future<UserModel?> loadSavedSession() async {
    final savedUser = await localStore.readUser();
    if (savedUser == null || savedUser.email.isEmpty) return savedUser;

    try {
      final rawUser = await apiClient.get('/users/me');
      final refreshedUser = UserModel.fromJson(
        Map<String, dynamic>.from(rawUser),
      );
      await localStore.saveUser(refreshedUser);
      final token = await localStore.readActiveToken();
      if (token != null && token.isNotEmpty) {
        await localStore.saveAccount(refreshedUser, token);
      }
      return refreshedUser;
    } on ApiException catch (error) {
      if (error.statusCode != 401) rethrow;
      await localStore.clearSession();
      await localStore.clearToken();
      return null;
    }
  }

  Future<UserModel> register({
    required String fullName,
    required String email,
    required String password,
    required String phone,
    required UserRole role,
  }) async {
    final payload = {
      'full_name': fullName.trim(),
      'email': email.trim(),
      'phone_number': phone.trim(),
      'password': password,
      'role': role.value,
    };

    final created = await apiClient.post('/users/register', payload);
    return UserModel.fromJson(Map<String, dynamic>.from(created));
  }

  Future<void> verifyMagicLink(String token) async {
    await apiClient.post('/users/verify-magic-link', {'token': token});
  }

  Future<void> resendMagicLink(String email) async {
    await apiClient.post('/users/resend-magic-link', {'email': email.trim()});
  }

  Future<UserModel> updateProfile({
    required String fullName,
    required String? phoneNumber,
  }) async {
    final result = await apiClient.request(
      'PATCH',
      '/users/me',
      body: {'full_name': fullName.trim(), 'phone_number': phoneNumber},
    );
    final user = UserModel.fromJson(Map<String, dynamic>.from(result));
    await localStore.saveUser(user);
    return user;
  }

  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    await apiClient.post('/users/me/change-password', {
      'current_password': currentPassword,
      'new_password': newPassword,
    });
  }

  Future<UserModel> login({
    required String identifier,
    required String password,
  }) async {
    final result = await apiClient.post('/users/login', {
      'identifier': identifier.trim(),
      'password': password,
    });

    final token = result['access_token'] as String;
    await localStore.saveToken(token);
    try {
      final rawUser = await apiClient.get('/users/me');
      final user = UserModel.fromJson(Map<String, dynamic>.from(rawUser));
      await localStore.saveAccount(user, token);
      return user;
    } catch (_) {
      await localStore.clearToken();
      rethrow;
    }
  }

  Future<void> logout() async {
    await localStore.clearSession();
    await localStore.clearToken();
  }

  Future<List<UserModel>> savedAccounts() => localStore.readSavedAccounts();

  Future<UserModel> activateSavedAccount(String userId) async {
    await localStore.activateSavedAccount(userId);
    try {
      final rawUser = await apiClient.get('/users/me');
      final user = UserModel.fromJson(Map<String, dynamic>.from(rawUser));
      final token = await localStore.readActiveToken();
      if (token == null || token.isEmpty) {
        throw StateError('active_session_token_missing');
      }
      await localStore.saveAccount(user, token);
      return user;
    } on ApiException catch (error) {
      if (error.statusCode == 401) {
        await localStore.clearSession();
        await localStore.clearToken();
      }
      rethrow;
    }
  }
}
