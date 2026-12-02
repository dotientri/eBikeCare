import 'package:flutter/material.dart';
import 'package:frontend/core/data/local_store.dart';
import 'package:frontend/core/localization/app_localizations.dart';

class SettingsPage extends StatefulWidget {
  const SettingsPage({required this.localStore, super.key});

  final LocalStore localStore;

  @override
  State<SettingsPage> createState() => _SettingsPageState();
}

class _SettingsPageState extends State<SettingsPage> {
  bool notifications = true;
  bool compactMode = false;
  bool biometricLogin = false;
  bool loading = true;
  String? loadError;

  @override
  void initState() {
    super.initState();
    _loadPreferences();
  }

  Future<void> _loadPreferences() async {
    try {
      final values = await Future.wait([
        widget.localStore.readPreference('notifications', fallback: true),
        widget.localStore.readPreference('compact_mode'),
        widget.localStore.readPreference('biometric_login'),
      ]);
      notifications = values[0];
      compactMode = values[1];
      biometricLogin = values[2];
      loadError = null;
    } catch (error) {
      loadError = localizedError(error, AppLocalizations.of(context));
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> _setPreference(String key, bool value) async {
    try {
      await widget.localStore.savePreference(key, value);
      if (!mounted) return;
      setState(() {
        switch (key) {
          case 'notifications':
            notifications = value;
          case 'compact_mode':
            compactMode = value;
          case 'biometric_login':
            biometricLogin = value;
        }
      });
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(localizedError(error, AppLocalizations.of(context))),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);

    return Scaffold(
      appBar: AppBar(title: Text(strings.text('settings'))),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : loadError != null
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(loadError!, textAlign: TextAlign.center),
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: () {
                        setState(() => loading = true);
                        _loadPreferences();
                      },
                      child: Text(strings.text('retry')),
                    ),
                  ],
                ),
              ),
            )
          : ListView(
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
              children: [
                _SettingsHeader(strings: strings),
                const SizedBox(height: 24),
                _SectionLabel(text: strings.text('preferences')),
                Card(
                  child: Column(
                    children: [
                      SwitchListTile.adaptive(
                        value: notifications,
                        onChanged: (value) =>
                            _setPreference('notifications', value),
                        secondary: const Icon(Icons.notifications_outlined),
                        title: Text(strings.text('notifications')),
                        subtitle: Text(strings.text('notificationsSubtitle')),
                      ),
                      const Divider(height: 1, indent: 68),
                      SwitchListTile.adaptive(
                        value: compactMode,
                        onChanged: (value) =>
                            _setPreference('compact_mode', value),
                        secondary: const Icon(Icons.view_compact_outlined),
                        title: Text(strings.text('compactMode')),
                        subtitle: Text(strings.text('compactModeSubtitle')),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 20),
                _SectionLabel(text: strings.text('security')),
                Card(
                  child: SwitchListTile.adaptive(
                    value: biometricLogin,
                    onChanged: (value) =>
                        _setPreference('biometric_login', value),
                    secondary: const Icon(Icons.fingerprint),
                    title: Text(strings.text('biometricLogin')),
                    subtitle: Text(strings.text('biometricLoginSubtitle')),
                  ),
                ),
                const SizedBox(height: 20),
                _SectionLabel(text: strings.text('language')),
                Card(
                  child: ListTile(
                    leading: const Icon(Icons.language),
                    title: Text(strings.text('appLanguage')),
                    subtitle: Text(
                      strings.isVietnamese ? 'Tiếng Việt' : 'English',
                    ),
                    trailing: SegmentedButton<String>(
                      segments: const [
                        ButtonSegment(value: 'vi', label: Text('VI')),
                        ButtonSegment(value: 'en', label: Text('EN')),
                      ],
                      selected: {strings.isVietnamese ? 'vi' : 'en'},
                      onSelectionChanged: (selection) {
                        strings.onLocaleChanged(Locale(selection.first));
                      },
                    ),
                  ),
                ),
                const SizedBox(height: 24),
                Center(
                  child: Text(
                    'EV Care 1.0.0',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ),
              ],
            ),
    );
  }
}

class _SettingsHeader extends StatelessWidget {
  const _SettingsHeader({required this.strings});

  final AppLocalizations strings;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.secondaryContainer,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        children: [
          Icon(
            Icons.tune,
            size: 34,
            color: Theme.of(context).colorScheme.onSecondaryContainer,
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Text(
              strings.text('settingsSubtitle'),
              style: Theme.of(context).textTheme.titleMedium
                  ?.copyWith(fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel({required this.text});

  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(left: 4, bottom: 8),
      child: Text(
        text.toUpperCase(),
        style: Theme.of(context).textTheme.labelMedium?.copyWith(
          color: Theme.of(context).colorScheme.primary,
          fontWeight: FontWeight.bold,
          letterSpacing: 1.1,
        ),
      ),
    );
  }
}
