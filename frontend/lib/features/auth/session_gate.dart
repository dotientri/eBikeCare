import 'dart:async';

import 'package:app_links/app_links.dart';
import 'package:flutter/material.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:frontend/features/auth/auth_repository.dart';
import 'package:frontend/features/auth/login_page.dart';
import 'package:frontend/features/home/home_page.dart';
import 'package:frontend/features/appointment/appointment_repository.dart';
import 'package:frontend/features/part/part_repository.dart';
import 'package:frontend/features/vehicle/vehicle_repository.dart';

class SessionGate extends StatefulWidget {
  const SessionGate({
    required this.authRepository,
    required this.vehicleRepository,
    required this.appointmentRepository,
    required this.partRepository,
    super.key,
  });

  final AuthRepository authRepository;
  final VehicleRepository vehicleRepository;
  final AppointmentRepository appointmentRepository;
  final PartRepository partRepository;

  @override
  State<SessionGate> createState() => _SessionGateState();
}

class _SessionGateState extends State<SessionGate> {
  UserModel? user;
  bool loading = true;
  String? sessionLoadError;
  final AppLinks _appLinks = AppLinks();
  final Set<String> _handledMagicTokens = {};
  StreamSubscription<Uri>? _linkSubscription;

  @override
  void initState() {
    super.initState();
    _loadSession();
    _loadInitialLink();
    _linkSubscription = _appLinks.uriLinkStream.listen(
      _handleMagicLink,
      onError: (Object error) {
        _showMessage(error.toString());
      },
    );
  }

  Future<void> _loadInitialLink() async {
    try {
      await _handleMagicLink(await _appLinks.getInitialLink());
    } catch (error) {
      _showMessage(error.toString());
    }
  }

  @override
  void dispose() {
    _linkSubscription?.cancel();
    super.dispose();
  }

  Future<void> _handleMagicLink(Uri? uri) async {
    if (uri == null ||
        uri.scheme != 'ebikecare' ||
        uri.host != 'auth' ||
        uri.path != '/verify') {
      return;
    }

    final strings = AppLocalizations.of(context);
    final token = uri.queryParameters['token'];
    if (token == null || token.isEmpty) {
      _showMessage(strings.text('invalidMagicLink'));
      return;
    }
    if (!_handledMagicTokens.add(token)) return;

    try {
      await widget.authRepository.verifyMagicLink(token);
      _showMessage(strings.text('accountVerified'));
    } catch (error) {
      _showMessage(localizedError(error, strings));
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(message)));
    });
  }

  Future<void> _loadSession() async {
    UserModel? savedUser;
    try {
      savedUser = await widget.authRepository.loadSavedSession();
      sessionLoadError = null;
    } catch (error) {
      sessionLoadError = error.toString();
    }
    if (mounted) {
      setState(() {
        user = savedUser;
        loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    if (sessionLoadError != null) {
      return Scaffold(
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('Không kiểm tra được phiên đăng nhập: $sessionLoadError'),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: () {
                    setState(() => loading = true);
                    _loadSession();
                  },
                  child: const Text('Thử lại'),
                ),
              ],
            ),
          ),
        ),
      );
    }

    if (user == null) {
      return LoginPage(
        authRepository: widget.authRepository,
        onLoggedIn: (loggedInUser) => setState(() => user = loggedInUser),
      );
    }

    return HomePage(
      user: user!,
      onUserUpdated: (updatedUser) => setState(() => user = updatedUser),
      authRepository: widget.authRepository,
      vehicleRepository: widget.vehicleRepository,
      appointmentRepository: widget.appointmentRepository,
      partRepository: widget.partRepository,
      onLogout: () async {
        await widget.authRepository.logout();
        if (mounted) {
          setState(() => user = null);
        }
      },
    );
  }
}
