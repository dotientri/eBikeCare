import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/data/local_store.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/account/account_page.dart';
import 'package:frontend/features/appointment/appointments_page.dart';
import 'package:frontend/features/appointment/appointment_repository.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:frontend/features/auth/auth_repository.dart';
import 'package:frontend/features/part/parts_page.dart';
import 'package:frontend/features/part/part_repository.dart';
import 'package:frontend/features/vehicle/vehicles_page.dart';
import 'package:frontend/features/vehicle/vehicle_repository.dart';
import 'package:frontend/features/settings/settings_page.dart';
import 'package:frontend/features/store/service_centers_page.dart';
import 'package:frontend/features/support/support_page.dart';
import 'package:frontend/features/workspace/role_workspace_page.dart';
import 'package:frontend/features/workspace/service_operations_page.dart';

class HomePage extends StatefulWidget {
  const HomePage({
    required this.user,
    required this.onUserUpdated,
    required this.onLogout,
    required this.authRepository,
    required this.vehicleRepository,
    required this.appointmentRepository,
    required this.partRepository,
    super.key,
  });

  final UserModel user;
  final ValueChanged<UserModel> onUserUpdated;
  final Future<void> Function() onLogout;
  final AuthRepository authRepository;
  final VehicleRepository vehicleRepository;
  final AppointmentRepository appointmentRepository;
  final PartRepository partRepository;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int tabIndex = 0;

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final localStore = LocalStore();
    final isCustomer = widget.user.role == null || widget.user.role == 'user';
    final pages = isCustomer
        ? [
            DashboardPage(
              user: widget.user,
              onOpenWorkspace: () => _openWorkspace(context),
              onOpenProfile: () => _openProfile(context),
              onOpenSettings: () => _openSettings(context, localStore),
              onOpenSupport: () => _openSupport(context),
            ),
            VehiclesPage(
              userId: widget.user.id,
              repository: widget.vehicleRepository,
            ),
            AppointmentsPage(
              userId: widget.user.id,
              repository: widget.appointmentRepository,
            ),
            ServiceCentersPage(apiClient: widget.authRepository.apiClient),
            PartsPage(repository: widget.partRepository, canReview: true),
          ]
        : [
            RoleDashboardPage(
              user: widget.user,
              apiClient: widget.authRepository.apiClient,
              onOpenWorkspace: () => setState(() => tabIndex = 1),
              onOpenAppointments: () => setState(() => tabIndex = 2),
            ),
            RoleWorkspacePage(
              user: widget.user,
              apiClient: widget.authRepository.apiClient,
            ),
            ServiceOperationsPage(
              apiClient: widget.authRepository.apiClient,
              user: widget.user,
            ),
          ];
    final labels = isCustomer
        ? [
            strings.text('home'),
            strings.text('myVehicles'),
            strings.text('appointments'),
            strings.text('serviceCenters'),
            strings.text('parts'),
          ]
        : [
            strings.text('home'),
            strings.text('workspace'),
            strings.text('appointmentManagement'),
          ];

    return Scaffold(
      appBar: AppBar(
        title: Text(labels[tabIndex.clamp(0, labels.length - 1)]),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 8),
            child: PopupMenuButton<String>(
              tooltip: strings.text('account'),
              icon: CircleAvatar(
                radius: 17,
                child: Text(
                  widget.user.fullName.isEmpty
                      ? '?'
                      : widget.user.fullName[0].toUpperCase(),
                ),
              ),
              onSelected: (value) async {
                if (value == 'workspace') {
                  _openWorkspace(context);
                } else if (value == 'profile') {
                  _openProfile(context);
                } else if (value == 'settings') {
                  _openSettings(context, localStore);
                } else if (value == 'support') {
                  _openSupport(context);
                } else if (value == 'switchAccount') {
                  await _switchAccount(strings);
                } else if (value == 'logout') {
                  await _confirmLogout(context, strings);
                }
              },
              itemBuilder: (_) => [
                if (widget.user.role != null && widget.user.role != 'user')
                  PopupMenuItem(
                    value: 'workspace',
                    child: ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.admin_panel_settings_outlined),
                      title: Text(strings.text('workspace')),
                    ),
                  ),
                PopupMenuItem(
                  value: 'profile',
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.person_outline),
                    title: Text(strings.text('profile')),
                  ),
                ),
                PopupMenuItem(
                  value: 'settings',
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.settings_outlined),
                    title: Text(strings.text('settings')),
                  ),
                ),
                PopupMenuItem(
                  value: 'support',
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.support_agent_outlined),
                    title: Text(strings.text('support')),
                  ),
                ),
                PopupMenuItem(
                  value: 'switchAccount',
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.switch_account_outlined),
                    title: Text(strings.text('switchAccount')),
                  ),
                ),
                PopupMenuItem(
                  value: 'logout',
                  child: ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: Icon(
                      Icons.logout,
                      color: Theme.of(context).colorScheme.error,
                    ),
                    title: Text(
                      strings.text('logout'),
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.error,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
      body: pages[tabIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: tabIndex,
        onDestinationSelected: (value) => setState(() => tabIndex = value),
        destinations: isCustomer
            ? [
                NavigationDestination(
                  icon: const Icon(Icons.dashboard_outlined),
                  selectedIcon: const Icon(Icons.dashboard),
                  label: strings.text('home'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.electric_scooter_outlined),
                  selectedIcon: const Icon(Icons.electric_scooter),
                  label: strings.text('myVehicles'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.event_outlined),
                  selectedIcon: const Icon(Icons.event),
                  label: strings.text('appointments'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.map_outlined),
                  selectedIcon: const Icon(Icons.map),
                  label: strings.text('serviceCenters'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.build_outlined),
                  selectedIcon: const Icon(Icons.build),
                  label: strings.text('parts'),
                ),
              ]
            : [
                NavigationDestination(
                  icon: const Icon(Icons.dashboard_outlined),
                  selectedIcon: const Icon(Icons.dashboard),
                  label: strings.text('home'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.admin_panel_settings_outlined),
                  selectedIcon: const Icon(Icons.admin_panel_settings),
                  label: strings.text('workspace'),
                ),
                NavigationDestination(
                  icon: const Icon(Icons.event_note_outlined),
                  selectedIcon: const Icon(Icons.event_note),
                  label: strings.text('appointmentManagement'),
                ),
              ],
      ),
    );
  }

  Future<void> _switchAccount(AppLocalizations strings) async {
    try {
      final accounts = await widget.authRepository.savedAccounts();
      if (!mounted) return;
      final action = await showModalBottomSheet<String>(
        context: context,
        showDragHandle: true,
        useSafeArea: true,
        builder: (context) => SafeArea(
          child: ListView(
            shrinkWrap: true,
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 20),
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 8),
                child: Text(
                  strings.text('switchAccount'),
                  style: Theme.of(context).textTheme.titleLarge,
                ),
              ),
              for (final account in accounts)
                ListTile(
                  leading: CircleAvatar(
                    child: Text(
                      account.fullName.isEmpty
                          ? '?'
                          : account.fullName[0].toUpperCase(),
                    ),
                  ),
                  title: Text(account.fullName),
                  subtitle: Text(
                    '${account.email} · ${strings.text(_roleLabel(account.role))}',
                  ),
                  trailing: account.id == widget.user.id
                      ? const Icon(Icons.check_circle, color: Colors.green)
                      : null,
                  onTap: () => Navigator.pop(context, account.id),
                ),
              const Divider(),
              ListTile(
                leading: const Icon(Icons.person_add_alt_1),
                title: Text(strings.text('addAccount')),
                subtitle: Text(strings.text('savedAccountHint')),
                onTap: () => Navigator.pop(context, '__add_account__'),
              ),
            ],
          ),
        ),
      );
      if (action == null || !mounted) return;
      if (action == '__add_account__') {
        await widget.onLogout();
        return;
      }
      final user = await widget.authRepository.activateSavedAccount(action);
      if (!mounted) return;
      widget.onUserUpdated(user);
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(localizedError(error, strings))));
    }
  }

  String _roleLabel(String? role) => switch (role) {
    'admin' => 'roleAdmin',
    'store_manager' => 'roleManager',
    'staff' => 'roleStaff',
    _ => 'roleUser',
  };

  Future<void> _confirmLogout(
    BuildContext context,
    AppLocalizations strings,
  ) async {
    final confirmed = await showDialog<bool>(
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

    if (confirmed == true) await widget.onLogout();
  }

  void _openWorkspace(BuildContext context) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => RoleWorkspacePage(
          user: widget.user,
          apiClient: widget.authRepository.apiClient,
        ),
      ),
    );
  }

  void _openProfile(BuildContext context) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => AccountPage(
          user: widget.user,
          authRepository: widget.authRepository,
          onUserUpdated: widget.onUserUpdated,
          onLogout: widget.onLogout,
        ),
      ),
    );
  }

  void _openSettings(BuildContext context, LocalStore localStore) {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => SettingsPage(localStore: localStore)),
    );
  }

  void _openSupport(BuildContext context) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => SupportPage(
          userId: widget.user.id,
          apiClient: widget.authRepository.apiClient,
        ),
      ),
    );
  }
}

class RoleDashboardPage extends StatelessWidget {
  const RoleDashboardPage({
    required this.user,
    required this.apiClient,
    required this.onOpenWorkspace,
    required this.onOpenAppointments,
    super.key,
  });

  final UserModel user;
  final ApiClient apiClient;
  final VoidCallback onOpenWorkspace;
  final VoidCallback onOpenAppointments;

  @override
  Widget build(BuildContext context) {
    final isAdmin = user.role == 'admin';
    final isManager = user.role == 'store_manager';
    final title = isAdmin
        ? 'Trung tâm quản trị EV Care'
        : isManager
        ? 'Vận hành cửa hàng'
        : 'Bàn làm việc nhân viên';
    final description = isAdmin
        ? 'Quản lý người dùng, chi nhánh, phụ tùng, tồn kho và hoạt động toàn hệ thống.'
        : isManager
        ? 'Theo dõi lịch bảo dưỡng, phụ tùng và tồn kho tại cửa hàng được giao.'
        : 'Xử lý lịch hẹn, cập nhật tiến độ sửa chữa và tra cứu phụ tùng cửa hàng.';
    final countPaths = isAdmin
        ? const [
            ('Người dùng', '/users/'),
            ('Cửa hàng', '/stores/'),
            ('Phụ tùng', '/parts/'),
          ]
        : [
            ('Lịch cửa hàng', '/appointments/store/${user.storeId ?? ''}'),
            (
              'Mặt hàng tồn kho',
              '/store-inventory/store/${user.storeId ?? ''}',
            ),
          ];

    return RefreshIndicator(
      onRefresh: () async {},
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            'Xin chào, ${user.fullName}',
            style: Theme.of(context).textTheme.headlineSmall
                ?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 16),
          Card(
            color: Theme.of(context).colorScheme.primaryContainer,
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    isAdmin
                        ? Icons.admin_panel_settings
                        : isManager
                        ? Icons.storefront
                        : Icons.build_circle_outlined,
                    size: 36,
                    color: Theme.of(context).colorScheme.primary,
                  ),
                  const SizedBox(height: 12),
                  Text(title, style: Theme.of(context).textTheme.titleLarge),
                  const SizedBox(height: 8),
                  Text(description),
                  if (!isAdmin && user.storeId == null) ...[
                    const SizedBox(height: 12),
                    const Text(
                      'Tài khoản chưa được gán cửa hàng. Vui lòng liên hệ quản trị viên.',
                    ),
                  ],
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          for (final (label, path) in countPaths)
            FutureBuilder<dynamic>(
              future: path.endsWith('/')
                  ? apiClient.get(path)
                  : apiClient.get(path),
              builder: (context, snapshot) => Card(
                child: ListTile(
                  leading: const Icon(Icons.analytics_outlined),
                  title: Text(label),
                  subtitle: Text(
                    snapshot.hasError
                        ? 'Không tải được dữ liệu'
                        : snapshot.data is List
                        ? '${(snapshot.data as List).length} bản ghi'
                        : snapshot.connectionState == ConnectionState.waiting
                        ? 'Đang tải...'
                        : 'Chưa có dữ liệu',
                  ),
                ),
              ),
            ),
          if (isAdmin || isManager) RevenueSummaryCard(apiClient: apiClient),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: onOpenWorkspace,
            icon: const Icon(Icons.dashboard_customize_outlined),
            label: const Text('Mở quản trị theo vai trò'),
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: onOpenAppointments,
            icon: const Icon(Icons.event_note_outlined),
            label: const Text('Mở lịch dịch vụ'),
          ),
        ],
      ),
    );
  }
}

class RevenueSummaryCard extends StatefulWidget {
  const RevenueSummaryCard({required this.apiClient, super.key});

  final ApiClient apiClient;

  @override
  State<RevenueSummaryCard> createState() => _RevenueSummaryCardState();
}

class _RevenueSummaryCardState extends State<RevenueSummaryCard> {
  Map<String, dynamic>? _report;
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted) {
      setState(() {
        _loading = true;
        _error = null;
      });
    }
    try {
      final result = await widget.apiClient.get('/reports/revenue');
      if (!mounted) return;
      setState(() {
        _report = Map<String, dynamic>.from(result as Map);
        _loading = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _error = error.toString();
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final stores = List<dynamic>.from(_report?['stores'] ?? const []);
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.payments_outlined),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Doanh thu dịch vụ',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                ),
                IconButton(
                  tooltip: 'Làm mới doanh thu',
                  onPressed: _loading ? null : _load,
                  icon: const Icon(Icons.refresh),
                ),
              ],
            ),
            if (_loading)
              const LinearProgressIndicator()
            else if (_error != null)
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Không tải được báo cáo: $_error'),
                  TextButton(onPressed: _load, child: const Text('Thử lại')),
                ],
              )
            else ...[
              _RevenueMetric(
                label: 'Đã lập hóa đơn',
                amount: _report?['billed_revenue'],
              ),
              _RevenueMetric(
                label: 'Đã thu tiền',
                amount: _report?['collected_revenue'],
              ),
              _RevenueMetric(
                label: 'Chưa thu',
                amount: _report?['outstanding_amount'],
              ),
              if (stores.length > 1) ...[
                const Divider(),
                for (final rawStore in stores)
                  Builder(
                    builder: (context) {
                      final store = Map<String, dynamic>.from(rawStore as Map);
                      return ListTile(
                        contentPadding: EdgeInsets.zero,
                        title: Text(
                          store['store_name']?.toString() ?? 'Cửa hàng',
                        ),
                        subtitle: Text(
                          'Đã lập: ${_formatDashboardMoney(store['billed_revenue'])} · '
                          'Đã thu: ${_formatDashboardMoney(store['collected_revenue'])}',
                        ),
                        trailing: Text(
                          'Nợ ${_formatDashboardMoney(store['outstanding_amount'])}',
                        ),
                      );
                    },
                  ),
              ],
            ],
          ],
        ),
      ),
    );
  }
}

class _RevenueMetric extends StatelessWidget {
  const _RevenueMetric({required this.label, required this.amount});

  final String label;
  final dynamic amount;

  @override
  Widget build(BuildContext context) => ListTile(
    contentPadding: EdgeInsets.zero,
    dense: true,
    title: Text(label),
    trailing: Text(
      _formatDashboardMoney(amount),
      style: Theme.of(context).textTheme.titleSmall
          ?.copyWith(fontWeight: FontWeight.bold),
    ),
  );
}

String _formatDashboardMoney(dynamic value) {
  final amount = (value as num?)?.round() ?? 0;
  final digits = amount.toString();
  return '${digits.replaceAllMapped(RegExp(r'\B(?=(\d{3})+(?!\d))'), (match) => '.')} đ';
}

class DashboardPage extends StatelessWidget {
  const DashboardPage({
    required this.user,
    required this.onOpenWorkspace,
    required this.onOpenProfile,
    required this.onOpenSettings,
    required this.onOpenSupport,
    super.key,
  });

  final UserModel user;
  final VoidCallback onOpenWorkspace;
  final VoidCallback onOpenProfile;
  final VoidCallback onOpenSettings;
  final VoidCallback onOpenSupport;

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    return RefreshIndicator(
      onRefresh: () async {},
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            'Xin chào, ${user.fullName.isNotEmpty ? user.fullName : 'bạn'}',
            style: Theme.of(context).textTheme.headlineSmall
                ?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 16),
          Card(
            clipBehavior: Clip.antiAlias,
            child: Container(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [
                    Theme.of(context).colorScheme.primary,
                    Theme.of(context).colorScheme.primary
                        .withValues(alpha: .82),
                  ],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
              ),
              padding: const EdgeInsets.all(22),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(
                    Icons.electric_bike,
                    color: Colors.white,
                    size: 34,
                  ),
                  const SizedBox(height: 16),
                  Text(
                    strings.text('evCareOverviewTitle'),
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: Colors.white,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    strings.text('evCareOverviewBody'),
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: Colors.white.withValues(alpha: .92),
                      height: 1.45,
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Row(
                children: [
                  const CircleAvatar(
                    radius: 28,
                    child: Icon(Icons.verified_user),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          user.email,
                          style: const TextStyle(fontWeight: FontWeight.bold),
                        ),
                        Text(
                          user.isVerified
                              ? 'Tài khoản đã xác thực'
                              : 'Chưa xác thực email',
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
          if (user.role != null && user.role != 'user') ...[
            const SizedBox(height: 20),
            _RoleWorkspaceCard(user: user, onTap: onOpenWorkspace),
          ],
          const SizedBox(height: 16),
          const _InfoTile(
            icon: Icons.route_outlined,
            title: 'EV Care',
            subtitle: 'Một nền tảng theo dõi xe và dịch vụ đa hãng tại TP. Hồ Chí Minh.',
          ),
          const _InfoTile(
            icon: Icons.fact_check_outlined,
            title: 'Thông tin minh bạch',
            subtitle:
                'Theo dõi trạng thái sửa chữa, báo giá và lịch sử dịch vụ.',
          ),
          const SizedBox(height: 20),
          Text(
            'Truy cập nhanh',
            style: Theme.of(context).textTheme.titleMedium
                ?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              OutlinedButton.icon(
                onPressed: onOpenProfile,
                icon: const Icon(Icons.person_outline),
                label: Text(AppLocalizations.of(context).text('profile')),
              ),
              OutlinedButton.icon(
                onPressed: onOpenSettings,
                icon: const Icon(Icons.settings_outlined),
                label: Text(AppLocalizations.of(context).text('settings')),
              ),
              OutlinedButton.icon(
                onPressed: onOpenSupport,
                icon: const Icon(Icons.support_agent_outlined),
                label: Text(AppLocalizations.of(context).text('support')),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _RoleWorkspaceCard extends StatelessWidget {
  const _RoleWorkspaceCard({required this.user, required this.onTap});

  final UserModel user;
  final VoidCallback onTap;

  String _roleKey() {
    switch (user.role) {
      case 'admin':
        return 'roleAdmin';
      case 'store_manager':
        return 'roleManager';
      case 'staff':
        return 'roleStaff';
      default:
        return 'roleUser';
    }
  }

  String _descriptionKey() {
    switch (user.role) {
      case 'admin':
        return 'adminWorkspace';
      case 'store_manager':
        return 'managerWorkspace';
      default:
        return 'staffWorkspace';
    }
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final scheme = Theme.of(context).colorScheme;

    return Card(
      color: scheme.tertiaryContainer,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(20),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(
                    Icons.admin_panel_settings_outlined,
                    color: scheme.primary,
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      strings.text('roleWorkspace'),
                      style: Theme.of(context).textTheme.titleMedium
                          ?.copyWith(fontWeight: FontWeight.bold),
                    ),
                  ),
                  const Icon(Icons.arrow_forward, size: 18),
                ],
              ),
              const SizedBox(height: 10),
              Text(strings.text(_descriptionKey())),
              const SizedBox(height: 14),
              Wrap(
                spacing: 8,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  Text(
                    '${strings.text('roleAccess')}:',
                    style: Theme.of(context).textTheme.labelLarge?.copyWith(
                      color: scheme.primary,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  Chip(label: Text(strings.text(_roleKey()))),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _InfoTile extends StatelessWidget {
  const _InfoTile({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: Icon(icon, color: const Color(0xfff16523)),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.bold)),
        subtitle: Text(subtitle),
      ),
    );
  }
}
