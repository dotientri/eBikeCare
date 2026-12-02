import 'package:flutter/material.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/auth/user_role.dart';
import 'package:frontend/features/auth/auth_repository.dart';

class LoginPage extends StatefulWidget {
  const LoginPage({
    required this.authRepository,
    required this.onLoggedIn,
    super.key,
  });

  final AuthRepository authRepository;
  final ValueChanged<dynamic> onLoggedIn;

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final identifierController = TextEditingController();
  final passwordController = TextEditingController();
  final fullNameController = TextEditingController();
  final emailController = TextEditingController();
  final phoneController = TextEditingController();
  final confirmPasswordController = TextEditingController();
  bool loading = false;
  bool isRegister = false;
  bool showResendVerification = false;

  @override
  void dispose() {
    identifierController.dispose();
    passwordController.dispose();
    fullNameController.dispose();
    emailController.dispose();
    phoneController.dispose();
    confirmPasswordController.dispose();
    super.dispose();
  }

  Future<void> _submitLogin() async {
    final strings = AppLocalizations.of(context);
    final identifier = identifierController.text;
    final password = passwordController.text;

    if (identifier.trim().isEmpty || password.isEmpty) {
      _showMessage(strings.text('fillLogin'));
      return;
    }

    setState(() => loading = true);

    try {
      final user = await widget.authRepository.login(
        identifier: identifier,
        password: password,
      );
      if (mounted) {
        setState(() => showResendVerification = false);
        widget.onLoggedIn(user);
      }
    } catch (error) {
      if (mounted) {
        final message = error.toString().toLowerCase();
        setState(
          () => showResendVerification =
              message.contains('account_not_verified') &&
              identifier.trim().contains('@'),
        );
      }
      _showMessage(localizedError(error, strings));
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> _submitRegister() async {
    final strings = AppLocalizations.of(context);
    final fullName = fullNameController.text;
    final email = emailController.text;
    final phone = phoneController.text;
    final password = passwordController.text;
    final confirmPassword = confirmPasswordController.text;

    if (fullName.trim().isEmpty || email.trim().isEmpty || password.isEmpty) {
      _showMessage(strings.text('fillRegister'));
      return;
    }

    if (password != confirmPassword) {
      _showMessage(strings.text('passwordMismatch'));
      return;
    }

    setState(() => loading = true);

    try {
      await widget.authRepository.register(
        fullName: fullName,
        email: email,
        password: password,
        phone: phone,
        role: UserRole.user,
      );

      if (mounted) {
        setState(() {
          isRegister = false;
          identifierController.text = email.trim();
          passwordController.clear();
        });
        _showMessage(strings.text('verificationEmailSent'));
      }
    } catch (error) {
      _showMessage(localizedError(error, strings));
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> _resendVerificationEmail() async {
    final strings = AppLocalizations.of(context);
    setState(() => loading = true);
    try {
      await widget.authRepository.resendMagicLink(identifierController.text);
      if (mounted) {
        setState(() => showResendVerification = false);
        _showMessage(strings.text('verificationEmailRequested'));
      }
    } catch (error) {
      _showMessage(localizedError(error, strings));
    } finally {
      if (mounted) setState(() => loading = false);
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

    return Scaffold(
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(28),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 430),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Icon(
                  Icons.electric_scooter,
                  size: 72,
                  color: Color(0xfff16523),
                ),
                const SizedBox(height: 16),
                Text(
                  'EV Care',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.headlineLarge
                      ?.copyWith(fontWeight: FontWeight.bold),
                ),
                Text(strings.text('appSubtitle'), textAlign: TextAlign.center),
                Align(
                  alignment: Alignment.centerRight,
                  child: TextButton.icon(
                    onPressed: () => strings.onLocaleChanged(
                      strings.isVietnamese
                          ? const Locale('en')
                          : const Locale('vi'),
                    ),
                    icon: const Icon(Icons.language),
                    label: Text(strings.text('language')),
                  ),
                ),
                const SizedBox(height: 28),
                SegmentedButton<bool>(
                  segments: [
                    ButtonSegment(
                      value: false,
                      label: Text(strings.text('login')),
                    ),
                    ButtonSegment(
                      value: true,
                      label: Text(strings.text('register')),
                    ),
                  ],
                  selected: {isRegister},
                  onSelectionChanged: (value) =>
                      setState(() => isRegister = value.first),
                ),
                const SizedBox(height: 20),
                if (isRegister) ...[
                  TextField(
                    controller: fullNameController,
                    decoration: InputDecoration(
                      labelText: strings.text('fullName'),
                      prefixIcon: Icon(Icons.person),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: emailController,
                    decoration: InputDecoration(
                      labelText: 'Email',
                      prefixIcon: Icon(Icons.email_outlined),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: phoneController,
                    decoration: InputDecoration(
                      labelText: strings.text('phone'),
                      prefixIcon: Icon(Icons.phone_outlined),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: passwordController,
                    obscureText: true,
                    decoration: InputDecoration(
                      labelText: strings.text('password'),
                      prefixIcon: Icon(Icons.lock_outline),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: confirmPasswordController,
                    obscureText: true,
                    decoration: InputDecoration(
                      labelText: strings.text('confirmPassword'),
                      prefixIcon: Icon(Icons.lock_reset_outlined),
                    ),
                  ),
                  const SizedBox(height: 20),
                  FilledButton.icon(
                    onPressed: loading ? null : _submitRegister,
                    icon: const Icon(Icons.person_add_alt_1),
                    label: Text(
                      loading
                          ? strings.text('creatingAccount')
                          : strings.text('createAccount'),
                    ),
                  ),
                ] else ...[
                  TextField(
                    controller: identifierController,
                    decoration: InputDecoration(
                      labelText: strings.text('emailOrPhone'),
                      prefixIcon: Icon(Icons.person_outline),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: passwordController,
                    obscureText: true,
                    decoration: InputDecoration(
                      labelText: strings.text('password'),
                      prefixIcon: Icon(Icons.lock_outline),
                    ),
                  ),
                  const SizedBox(height: 20),
                  FilledButton.icon(
                    onPressed: loading ? null : _submitLogin,
                    icon: const Icon(Icons.login),
                    label: Text(
                      loading
                          ? strings.text('loggingIn')
                          : strings.text('login'),
                    ),
                  ),
                  if (showResendVerification)
                    TextButton(
                      onPressed: loading ? null : _resendVerificationEmail,
                      child: Text(strings.text('resendVerificationEmail')),
                    ),
                ],
                TextButton(
                  onPressed: () => showDialog(
                    context: context,
                    builder: (_) => AlertDialog(
                      content: Text(strings.text('forgotPasswordMessage')),
                    ),
                  ),
                  child: Text(strings.text('forgotPassword')),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
