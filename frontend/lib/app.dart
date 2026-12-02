import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:frontend/core/config/app_config.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/core/theme/app_theme.dart';
import 'package:frontend/features/appointment/appointment_repository.dart';
import 'package:frontend/features/auth/session_gate.dart';
import 'package:frontend/features/auth/auth_repository.dart';
import 'package:frontend/features/part/part_repository.dart';
import 'package:frontend/features/vehicle/vehicle_repository.dart';

class EVCareApp extends StatefulWidget {
  const EVCareApp({super.key});

  @override
  State<EVCareApp> createState() => _EVCareAppState();
}

class _EVCareAppState extends State<EVCareApp> {
  Locale locale = const Locale('vi');

  @override
  Widget build(BuildContext context) {
    final apiClient = ApiClient(AppConfig.apiBaseUrl);
    final localStore = LocalStore();

    final authRepository = AuthRepository(
      apiClient: apiClient,
      localStore: localStore,
    );
    final vehicleRepository = VehicleRepository(
      apiClient: apiClient,
      localStore: localStore,
    );
    final appointmentRepository = AppointmentRepository(
      apiClient: apiClient,
      localStore: localStore,
    );
    final partRepository = PartRepository(
      apiClient: apiClient,
      localStore: localStore,
    );

    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'EV Care',
      locale: locale,
      supportedLocales: const [Locale('vi'), Locale('en')],
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      theme: AppTheme.light,
      home: AppLocalizations(
        locale: locale,
        onLocaleChanged: (value) => setState(() => locale = value),
        child: SessionGate(
          authRepository: authRepository,
          vehicleRepository: vehicleRepository,
          appointmentRepository: appointmentRepository,
          partRepository: partRepository,
        ),
      ),
    );
  }
}
