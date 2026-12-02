import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:path/path.dart' as p;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:sqflite/sqflite.dart';

class LocalStore {
  LocalStore();

  Database? _database;

  Future<Database> get database async {
    if (_database != null) return _database!;

    _database = await openDatabase(
      p.join(await getDatabasesPath(), 'ev_care.db'),
      version: 1,
      onCreate: (db, _) async {
        await db.execute(
          'CREATE TABLE session (id INTEGER PRIMARY KEY, user_json TEXT NOT NULL)',
        );
        await db.execute(
          'CREATE TABLE cache (key TEXT PRIMARY KEY, value TEXT NOT NULL)',
        );
      },
    );

    return _database!;
  }

  Future<void> saveUser(UserModel user) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('session_user', jsonEncode(user.toJson()));
      await _updateSavedUser(prefs, user);
      return;
    }

    await (await database).insert('session', {
      'id': 1,
      'user_json': jsonEncode(user.toJson()),
    }, conflictAlgorithm: ConflictAlgorithm.replace);
    final prefs = await SharedPreferences.getInstance();
    await _updateSavedUser(prefs, user);
  }

  Future<UserModel?> readUser() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString('session_user');
      if (raw == null) return null;
      return UserModel.fromJson(jsonDecode(raw));
    }

    final rows = await (await database).query('session', where: 'id = 1');
    if (rows.isEmpty) return null;

    final map = Map<String, dynamic>.from(
      jsonDecode(rows.first['user_json'] as String),
    );
    return UserModel.fromJson(map);
  }

  Future<void> clearSession() async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove('session_user');
      return;
    }

    await (await database).delete('session');
  }

  Future<void> cache(String key, dynamic value) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('cache_$key', jsonEncode(value));
      return;
    }

    await (await database).insert('cache', {
      'key': key,
      'value': jsonEncode(value),
    }, conflictAlgorithm: ConflictAlgorithm.replace);
  }

  Future<dynamic> readCache(String key) async {
    if (kIsWeb) {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString('cache_$key');
      return raw == null ? null : jsonDecode(raw);
    }

    final rows = await (await database).query(
      'cache',
      where: 'key = ?',
      whereArgs: [key],
    );

    if (rows.isEmpty) return null;
    return jsonDecode(rows.first['value'] as String);
  }

  Future<void> saveToken(String token) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', token);
  }

  Future<void> saveAccount(UserModel user, String token) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('access_token', token);
    await prefs.setString('account_token_${user.id}', token);
    await saveUser(user);
    await _updateSavedUser(prefs, user);
  }

  Future<List<UserModel>> readSavedAccounts() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString('saved_accounts');
    if (raw == null) return const [];
    final decoded = jsonDecode(raw);
    if (decoded is! List) {
      throw const FormatException('Saved account list is invalid.');
    }
    return decoded
        .whereType<Map>()
        .map(
          (account) => UserModel.fromJson(Map<String, dynamic>.from(account)),
        )
        .toList();
  }

  Future<UserModel> activateSavedAccount(String userId) async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('account_token_$userId');
    if (token == null || token.isEmpty) {
      throw StateError('saved_account_session_missing');
    }
    final accounts = await readSavedAccounts();
    UserModel? account;
    for (final saved in accounts) {
      if (saved.id == userId) {
        account = saved;
        break;
      }
    }
    if (account == null) throw StateError('saved_account_not_found');

    await prefs.setString('access_token', token);
    if (kIsWeb) {
      await prefs.setString('session_user', jsonEncode(account.toJson()));
    } else {
      await (await database).insert('session', {
        'id': 1,
        'user_json': jsonEncode(account.toJson()),
      }, conflictAlgorithm: ConflictAlgorithm.replace);
    }
    return account;
  }

  Future<String?> readActiveToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('access_token');
  }

  Future<void> _updateSavedUser(SharedPreferences prefs, UserModel user) async {
    final accounts = await readSavedAccounts();
    if (!accounts.any((account) => account.id == user.id)) return;
    final updated = [
      for (final account in accounts)
        if (account.id == user.id) user else account,
    ];
    await prefs.setString(
      'saved_accounts',
      jsonEncode(updated.map((account) => account.toJson()).toList()),
    );
  }

  Future<void> clearToken() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
  }

  Future<bool> readPreference(String key, {bool fallback = false}) async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getBool(key) ?? fallback;
  }

  Future<void> savePreference(String key, bool value) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(key, value);
  }
}
