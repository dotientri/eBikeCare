import 'package:flutter/material.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/auth/auth_repository.dart';
import 'package:frontend/features/auth/user_model.dart';

class AccountPage extends StatefulWidget {
  const AccountPage({
    required this.user,
    required this.authRepository,
    required this.onUserUpdated,
    required this.onLogout,
    super.key,
  });

  final UserModel user;
  final AuthRepository authRepository;
  final ValueChanged<UserModel> onUserUpdated;
  final Future<void> Function() onLogout;

  @override
  State<AccountPage> createState() => _AccountPageState();
}

class _AccountPageState extends State<AccountPage> {
  late UserModel _user = widget.user;
  bool _saving = false;

  Future<void> _editProfile() async {
    final name = TextEditingController(text: _user.fullName);
    final phone = TextEditingController(text: _user.phone ?? '');
    final formKey = GlobalKey<FormState>();
    final values = await showDialog<(String, String?)>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Chỉnh sửa hồ sơ'),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: name,
                maxLength: 100,
                decoration: const InputDecoration(labelText: 'Họ và tên'),
                validator: (value) => (value?.trim().length ?? 0) < 2
                    ? 'Tên phải có ít nhất 2 ký tự.'
                    : null,
              ),
              TextFormField(
                controller: phone,
                keyboardType: TextInputType.phone,
                maxLength: 15,
                decoration: const InputDecoration(labelText: 'Số điện thoại'),
                validator: (value) {
                  final number = value?.trim() ?? '';
                  if (number.isEmpty) return null;
                  if (number.length < 8 ||
                      !RegExp(r'^\+?\d+$').hasMatch(number)) {
                    return 'Số điện thoại không hợp lệ.';
                  }
                  return null;
                },
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () {
              if (!formKey.currentState!.validate()) return;
              Navigator.pop(context, (
                name.text.trim(),
                phone.text.trim().isEmpty ? null : phone.text.trim(),
              ));
            },
            child: const Text('Lưu'),
          ),
        ],
      ),
    );
    name.dispose();
    phone.dispose();
    if (values == null || !mounted) return;

    setState(() => _saving = true);
    try {
      final updated = await widget.authRepository.updateProfile(
        fullName: values.$1,
        phoneNumber: values.$2,
      );
      if (!mounted) return;
      setState(() => _user = updated);
      widget.onUserUpdated(updated);
      _showMessage('Đã cập nhật hồ sơ.');
    } catch (error) {
      _showMessage('Không cập nhật được hồ sơ: $error');
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _changePassword() async {
    final current = TextEditingController();
    final next = TextEditingController();
    final confirmation = TextEditingController();
    final formKey = GlobalKey<FormState>();
    final values = await showDialog<(String, String)>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Đổi mật khẩu'),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextFormField(
                controller: current,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'Mật khẩu hiện tại',
                ),
                validator: (value) =>
                    (value?.isEmpty ?? true) ? 'Nhập mật khẩu hiện tại.' : null,
              ),
              TextFormField(
                controller: next,
                obscureText: true,
                maxLength: 128,
                decoration: const InputDecoration(labelText: 'Mật khẩu mới'),
                validator: (value) => (value?.length ?? 0) < 8
                    ? 'Mật khẩu mới cần ít nhất 8 ký tự.'
                    : null,
              ),
              TextFormField(
                controller: confirmation,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'Nhập lại mật khẩu mới',
                ),
                validator: (value) =>
                    value != next.text ? 'Mật khẩu nhập lại không khớp.' : null,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () {
              if (!formKey.currentState!.validate()) return;
              Navigator.pop(context, (current.text, next.text));
            },
            child: const Text('Đổi mật khẩu'),
          ),
        ],
      ),
    );
    current.dispose();
    next.dispose();
    confirmation.dispose();
    if (values == null || !mounted) return;

    setState(() => _saving = true);
    try {
      await widget.authRepository.changePassword(
        currentPassword: values.$1,
        newPassword: values.$2,
      );
      _showMessage('Đã đổi mật khẩu.');
    } catch (error) {
      _showMessage('Không đổi được mật khẩu: $error');
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final initials = _user.fullName.trim().isEmpty
        ? '?'
        : _user.fullName.trim().substring(0, 1).toUpperCase();

    return Scaffold(
      appBar: AppBar(title: Text(strings.text('account'))),
      body: AbsorbPointer(
        absorbing: _saving,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
          children: [
            Container(
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.primary,
                borderRadius: BorderRadius.circular(24),
              ),
              child: Row(
                children: [
                  CircleAvatar(
                    radius: 34,
                    backgroundColor: Colors.white.withValues(alpha: .18),
                    child: Text(
                      initials,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 26,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _user.fullName,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          _user.email,
                          style: TextStyle(
                            color: Colors.white.withValues(alpha: .8),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),
            _SectionLabel(text: strings.text('personalInformation')),
            Card(
              child: Column(
                children: [
                  ListTile(
                    leading: const Icon(Icons.person_outline),
                    title: Text(strings.text('fullName')),
                    subtitle: Text(_user.fullName),
                  ),
                  const Divider(height: 1, indent: 68),
                  ListTile(
                    leading: const Icon(Icons.email_outlined),
                    title: const Text('Email'),
                    subtitle: Text(_user.email),
                  ),
                  const Divider(height: 1, indent: 68),
                  ListTile(
                    leading: const Icon(Icons.phone_outlined),
                    title: Text(strings.text('phone')),
                    subtitle: Text(_user.phone ?? strings.text('notProvided')),
                  ),
                  const Divider(height: 1, indent: 68),
                  ListTile(
                    leading: const Icon(Icons.admin_panel_settings_outlined),
                    title: Text(strings.text('roleAccess')),
                    subtitle: Text(_roleLabel(_user.role, strings)),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            _SectionLabel(text: strings.text('accountStatus')),
            Card(
              child: ListTile(
                leading: Icon(
                  _user.isVerified ? Icons.verified : Icons.info_outline,
                  color: _user.isVerified ? Colors.green : Colors.orange,
                ),
                title: Text(
                  _user.isVerified
                      ? strings.text('verifiedAccount')
                      : strings.text('unverifiedAccount'),
                ),
                subtitle: Text(strings.text('accountSecuritySubtitle')),
              ),
            ),
            const SizedBox(height: 20),
            OutlinedButton.icon(
              onPressed: _editProfile,
              icon: const Icon(Icons.edit_outlined),
              label: const Text('Chỉnh sửa hồ sơ'),
            ),
            OutlinedButton.icon(
              onPressed: _changePassword,
              icon: const Icon(Icons.lock_reset),
              label: const Text('Đổi mật khẩu'),
            ),
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: () => _confirmLogout(context, strings),
              icon: const Icon(Icons.logout),
              label: Text(strings.text('logout')),
              style: OutlinedButton.styleFrom(
                foregroundColor: Theme.of(context).colorScheme.error,
                side: BorderSide(color: Theme.of(context).colorScheme.error),
                padding: const EdgeInsets.symmetric(vertical: 14),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _confirmLogout(
    BuildContext context,
    AppLocalizations strings,
  ) async {
    final shouldLogout = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: Text(strings.text('logoutTitle')),
        content: Text(strings.text('logoutMessage')),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, false),
            child: Text(strings.text('cancel')),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(dialogContext, true),
            child: Text(strings.text('logout')),
          ),
        ],
      ),
    );

    if (shouldLogout == true && context.mounted) {
      await widget.onLogout();
      if (context.mounted) {
        Navigator.of(context).popUntil((route) => route.isFirst);
      }
    }
  }
}

String _roleLabel(String? role, AppLocalizations strings) {
  switch (role) {
    case 'admin':
      return strings.text('roleAdmin');
    case 'store_manager':
      return strings.text('roleManager');
    case 'staff':
      return strings.text('roleStaff');
    default:
      return strings.text('roleUser');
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
