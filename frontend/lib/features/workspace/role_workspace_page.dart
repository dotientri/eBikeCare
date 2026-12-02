import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:frontend/features/workspace/service_operations_page.dart';
import 'package:frontend/features/workspace/support_requests_admin_page.dart';
import 'package:frontend/features/workspace/inventory_management_page.dart';
import 'package:frontend/features/workspace/user_management_page.dart';

class RoleWorkspacePage extends StatefulWidget {
  const RoleWorkspacePage({
    required this.user,
    required this.apiClient,
    super.key,
  });

  final UserModel user;
  final ApiClient apiClient;

  @override
  State<RoleWorkspacePage> createState() => _RoleWorkspacePageState();
}

class _RoleWorkspacePageState extends State<RoleWorkspacePage> {
  late List<_WorkspaceAction> actions;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final strings = AppLocalizations.of(context);
    actions = _actionsForRole(strings);
  }

  List<_WorkspaceAction> _actionsForRole(AppLocalizations strings) {
    switch (widget.user.role) {
      case 'admin':
        return [
          _WorkspaceAction(
            'usersManagement',
            '/users/',
            Icons.people_outline,
            destination: 'users',
          ),
          _WorkspaceAction(
            'storesManagement',
            '/stores/',
            Icons.storefront_outlined,
          ),
          _WorkspaceAction(
            'partsManagement',
            '/parts/',
            Icons.inventory_2_outlined,
          ),
          _WorkspaceAction(
            'partsManagement',
            '/store-inventory/',
            Icons.warehouse_outlined,
            destination: 'inventory',
          ),
          _WorkspaceAction(
            'serviceLogsManagement',
            '/service-logs/',
            Icons.history_outlined,
          ),
          _WorkspaceAction(
            'appointmentManagement',
            '/stores/',
            Icons.event_note_outlined,
            destination: 'appointments',
          ),
          _WorkspaceAction(
            'supportQueue',
            '/support-requests',
            Icons.support_agent,
            destination: 'support',
          ),
        ];
      case 'store_manager':
        if (widget.user.storeId == null) {
          return [
            _WorkspaceAction(
              'appointmentManagement',
              '/stores/active',
              Icons.event_note_outlined,
              destination: 'appointments',
            ),
          ];
        }
        return [
          _WorkspaceAction(
            'partsManagement',
            '/store-inventory/store/${widget.user.storeId}',
            Icons.inventory_2_outlined,
            destination: 'inventory',
          ),
          _WorkspaceAction(
            'serviceLogsManagement',
            '/service-logs/store/${widget.user.storeId}',
            Icons.analytics_outlined,
          ),
          _WorkspaceAction(
            'evidenceManagement',
            '/repair-evidences/store/${widget.user.storeId}',
            Icons.photo_library_outlined,
          ),
          _WorkspaceAction(
            'appointmentManagement',
            '/stores/active',
            Icons.event_note_outlined,
            destination: 'appointments',
          ),
        ];
      case 'staff':
        if (widget.user.storeId == null) {
          return [
            _WorkspaceAction(
              'appointmentManagement',
              '/stores/active',
              Icons.event_note_outlined,
              destination: 'appointments',
            ),
          ];
        }
        return [
          _WorkspaceAction(
            'partsManagement',
            '/store-inventory/store/${widget.user.storeId}',
            Icons.inventory_2_outlined,
            destination: 'inventory',
          ),
          _WorkspaceAction(
            'serviceLogsManagement',
            '/service-logs/store/${widget.user.storeId}',
            Icons.history_outlined,
          ),
          _WorkspaceAction(
            'evidenceManagement',
            '/repair-evidences/store/${widget.user.storeId}',
            Icons.photo_library_outlined,
          ),
          _WorkspaceAction(
            'appointmentManagement',
            '/stores/active',
            Icons.event_note_outlined,
            destination: 'appointments',
          ),
        ];
      default:
        return [];
    }
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(strings.text('workspace'))),
      body: RefreshIndicator(
        onRefresh: () async => setState(() {}),
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
          children: [
            _WorkspaceHero(user: widget.user, strings: strings),
            const SizedBox(height: 24),
            Text(
              strings.text('workspaceTitle'),
              style: Theme.of(context).textTheme.headlineSmall
                  ?.copyWith(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 4),
            Text(strings.text('workspaceSubtitle')),
            const SizedBox(height: 16),
            ...actions.map(
              (action) => _WorkspaceCard(
                action: action,
                apiClient: widget.apiClient,
                strings: strings,
                user: widget.user,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _WorkspaceAction {
  const _WorkspaceAction(
    this.labelKey,
    this.path,
    this.icon, {
    this.destination,
  });

  final String labelKey;
  final String path;
  final IconData icon;
  final String? destination;
}

class _WorkspaceCard extends StatelessWidget {
  const _WorkspaceCard({
    required this.action,
    required this.apiClient,
    required this.strings,
    required this.user,
  });

  final _WorkspaceAction action;
  final ApiClient apiClient;
  final AppLocalizations strings;
  final UserModel user;

  @override
  Widget build(BuildContext context) {
    if (action.destination != null) {
      return Card(
        margin: const EdgeInsets.only(bottom: 12),
        child: ListTile(
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 18,
            vertical: 8,
          ),
          leading: CircleAvatar(
            backgroundColor: Theme.of(context).colorScheme.primaryContainer,
            child: Icon(action.icon),
          ),
          title: Text(
            strings.text(action.labelKey),
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
          trailing: const Icon(Icons.chevron_right),
          onTap: () {
            final page = switch (action.destination) {
              'appointments' => ServiceOperationsPage(
                apiClient: apiClient,
                user: user,
              ),
              'support' => SupportRequestsAdminPage(apiClient: apiClient),
              'inventory' => InventoryManagementPage(
                apiClient: apiClient,
                user: user,
              ),
              'users' => UserManagementPage(
                apiClient: apiClient,
                adminId: user.id,
              ),
              _ => null,
            };
            if (page != null) {
              Navigator.of(context)
                  .push(MaterialPageRoute<void>(builder: (_) => page));
            }
          },
        ),
      );
    }
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: FutureBuilder<dynamic>(
        future: apiClient.get(action.path),
        builder: (context, snapshot) {
          final data = snapshot.data;
          final count = data is List ? data.length : null;
          return ListTile(
            contentPadding: const EdgeInsets.symmetric(
              horizontal: 18,
              vertical: 8,
            ),
            leading: CircleAvatar(
              backgroundColor: Theme.of(context).colorScheme.primaryContainer,
              child: Icon(action.icon),
            ),
            title: Text(
              strings.text(action.labelKey),
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: Text(
              snapshot.hasError
                  ? strings.text('loadFailed')
                  : count == null
                  ? '...'
                  : '$count ${strings.text('records')}',
            ),
            trailing: snapshot.connectionState == ConnectionState.waiting
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : Icon(
                    snapshot.hasError
                        ? Icons.error_outline
                        : Icons.chevron_right,
                  ),
            onTap: () => Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => _WorkspaceRecordsPage(
                  action: action,
                  apiClient: apiClient,
                  user: user,
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _WorkspaceRecordsPage extends StatefulWidget {
  const _WorkspaceRecordsPage({
    required this.action,
    required this.apiClient,
    required this.user,
  });

  final _WorkspaceAction action;
  final ApiClient apiClient;
  final UserModel user;

  @override
  State<_WorkspaceRecordsPage> createState() => _WorkspaceRecordsPageState();
}

class _WorkspaceRecordsPageState extends State<_WorkspaceRecordsPage> {
  List<dynamic> _records = [];
  Map<String, String> _partNames = {};
  bool _loading = true;
  String? _error;

  bool get _isInventory => widget.action.path.startsWith('/store-inventory/');
  bool get _isServiceLogs => widget.action.path.startsWith('/service-logs/');
  bool get _canManage =>
      widget.user.role == 'admin' &&
      (widget.action.path.startsWith('/stores/') ||
          widget.action.path.startsWith('/parts/'));

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final strings = AppLocalizations.of(context);
    try {
      final result = await widget.apiClient.get(widget.action.path);
      _records = List<dynamic>.from(result);
      if (_isInventory) {
        final parts = await widget.apiClient.get('/parts/');
        _partNames = {
          for (final part in List<dynamic>.from(parts))
            part['id'].toString(): part['part_name']?.toString() ?? '',
        };
      }
      _error = null;
    } catch (error) {
      _error = localizedError(error, strings);
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _editQuantity(Map<String, dynamic> record) async {
    final controller = TextEditingController(
      text: record['stock_quantity']?.toString() ?? '0',
    );
    final formKey = GlobalKey<FormState>();
    final quantity = await showDialog<int>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Cập nhật tồn kho'),
        content: Form(
          key: formKey,
          child: TextFormField(
            controller: controller,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Số lượng'),
            validator: (value) {
              final parsed = int.tryParse(value?.trim() ?? '');
              return parsed == null || parsed < 0
                  ? 'Nhập số nguyên không âm.'
                  : null;
            },
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text(AppLocalizations.of(context).text('cancel')),
          ),
          FilledButton(
            onPressed: () {
              if (!formKey.currentState!.validate()) return;
              Navigator.pop(context, int.parse(controller.text.trim()));
            },
            child: Text(AppLocalizations.of(context).text('save')),
          ),
        ],
      ),
    );
    controller.dispose();
    if (quantity == null) return;

    try {
      final storeId = widget.user.storeId;
      if (storeId == null) throw StateError('store_required_for_inventory');
      final partId = record['part_id'].toString();
      await widget.apiClient.request(
        'PATCH',
        '/store-inventory/store/$storeId/part/$partId?quantity=$quantity',
      );
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(const SnackBar(content: Text('Đã cập nhật tồn kho.')));
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(localizedError(error, AppLocalizations.of(context))),
          ),
        );
      }
    }
  }

  Future<void> _saveRecord([Map<String, dynamic>? record]) async {
    final kind = widget.action.path.startsWith('/stores/')
        ? _RecordKind.store
        : widget.action.path.startsWith('/parts/')
        ? _RecordKind.part
        : _RecordKind.serviceLog;
    final result = await showDialog<Map<String, dynamic>>(
      context: context,
      builder: (context) => _WorkspaceRecordDialog(kind: kind, record: record),
    );
    if (result == null) return;
    try {
      if (kind == _RecordKind.serviceLog) {
        final id = record?['id']?.toString();
        await widget.apiClient.request(
          id == null ? 'POST' : 'PATCH',
          id == null ? '/service-logs/' : '/service-logs/$id/amount',
          body: result,
        );
      } else {
        final id = record?['id']?.toString();
        await widget.apiClient.request(
          id == null ? 'POST' : 'PUT',
          id == null ? widget.action.path : '${widget.action.path}$id',
          body: result,
        );
      }
      await _load();
      if (mounted) setState(() {});
      _showMessage(
        record == null ? 'Đã thêm bản ghi.' : 'Đã cập nhật bản ghi.',
      );
    } catch (error) {
      _showMessage('Không lưu được bản ghi: $error');
    }
  }

  Future<void> _deleteRecord(Map<String, dynamic> record) async {
    final id = record['id']?.toString();
    if (id == null) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xóa bản ghi?'),
        content: Text(
          'Xóa "${_recordTitle(record)}"? Thao tác này không thể hoàn tác.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Xóa'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;
    try {
      await widget.apiClient.request('DELETE', '${widget.action.path}$id');
      await _load();
      if (mounted) setState(() {});
      _showMessage('Đã xóa bản ghi.');
    } catch (error) {
      _showMessage('Không xóa được bản ghi: $error');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  void _showRecord(Map<String, dynamic> record) {
    if (_isServiceLogs) {
      _showServiceLog(record);
      return;
    }
    final entries = record.entries
        .where(
          (entry) =>
              entry.value != null &&
              entry.key != 'password_hash' &&
              entry.key != 'token',
        )
        .toList();
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder: (context) => ListView(
        shrinkWrap: true,
        padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
        children: [
          Text(
            _recordTitle(record),
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 8),
          for (final entry in entries)
            ListTile(
              dense: true,
              title: Text(_fieldLabel(entry.key)),
              subtitle: SelectableText(entry.value.toString()),
            ),
        ],
      ),
    );
  }

  void _showServiceLog(Map<String, dynamic> record) {
    final details = List<dynamic>.from(record['details'] as List? ?? const []);
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      isScrollControlled: true,
      builder: (context) => ListView(
        shrinkWrap: true,
        padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
        children: [
          Text(
            record['service_type']?.toString() ?? 'Lịch sử dịch vụ',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 12),
          _ServiceLogInfo(
            label: 'Khách hàng',
            value: record['customer_name']?.toString(),
          ),
          _ServiceLogInfo(
            label: 'Xe',
            value:
                [
                      record['vehicle_name']?.toString(),
                      if (record['frame_number'] != null)
                        'Số khung ${record['frame_number']}',
                    ]
                    .whereType<String>()
                    .where((value) => value.isNotEmpty)
                    .join(' · '),
          ),
          _ServiceLogInfo(
            label: 'Chi nhánh',
            value: record['store_name']?.toString(),
          ),
          _ServiceLogInfo(
            label: 'Kỹ thuật viên',
            value: record['completed_by_name']?.toString() ?? 'Chưa ghi nhận',
          ),
          _ServiceLogInfo(
            label: 'Hoàn tất',
            value: _formatServiceLogDate(record['completed_at']),
          ),
          _ServiceLogInfo(
            label: 'Số km',
            value: record['odometer_km'] == null
                ? null
                : '${record['odometer_km']} km',
          ),
          _ServiceLogInfo(
            label: 'Khách mô tả',
            value: record['appointment_notes']?.toString(),
          ),
          _ServiceLogInfo(
            label: 'Chẩn đoán',
            value: record['diagnosis']?.toString(),
          ),
          _ServiceLogInfo(
            label: 'Công việc đã làm',
            value: record['work_performed']?.toString(),
          ),
          const Divider(),
          Text(
            'Phụ tùng sử dụng',
            style: Theme.of(context).textTheme.titleMedium,
          ),
          if (details.isEmpty)
            const ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text('Không ghi nhận phụ tùng.'),
            )
          else
            for (final raw in details)
              ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(raw['part_name']?.toString() ?? 'Phụ tùng'),
                subtitle: Text(
                  '${raw['quantity']} × ${raw['price_applied']} đ',
                ),
                trailing: Text(
                  '${((raw['quantity'] as num?)?.toDouble() ?? 0) * ((raw['price_applied'] as num?)?.toDouble() ?? 0)} đ',
                ),
              ),
          const Divider(),
          ListTile(
            contentPadding: EdgeInsets.zero,
            title: const Text('Tổng thanh toán'),
            trailing: Text('${record['total_amount'] ?? 0} đ'),
          ),
        ],
      ),
    );
  }

  String _formatServiceLogDate(dynamic value) {
    final date = DateTime.tryParse(value?.toString() ?? '')?.toLocal();
    if (date == null) return 'Không rõ';
    String twoDigits(int number) => number.toString().padLeft(2, '0');
    return '${twoDigits(date.day)}/${twoDigits(date.month)}/${date.year} '
        '${twoDigits(date.hour)}:${twoDigits(date.minute)}';
  }

  String _recordTitle(Map<String, dynamic> record) {
    if (_isInventory) {
      final partId = record['part_id']?.toString();
      return _partNames[partId] ?? 'Phụ tùng';
    }
    for (final key in [
      'store_name',
      'part_name',
      'full_name',
      'service_type',
      'subject',
      'id',
    ]) {
      final value = record[key]?.toString();
      if (value != null && value.isNotEmpty) return value;
    }
    return 'Bản ghi';
  }

  String _fieldLabel(String value) => value
      .replaceAll('_', ' ')
      .split(' ')
      .map(
        (word) => word.isEmpty
            ? word
            : '${word[0].toUpperCase()}${word.substring(1)}',
      )
      .join(' ');

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(strings.text(widget.action.labelKey))),
      floatingActionButton: _canManage
          ? FloatingActionButton.extended(
              onPressed: () => _saveRecord(),
              icon: const Icon(Icons.add),
              label: const Text('Thêm mới'),
            )
          : null,
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(_error!, textAlign: TextAlign.center),
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: () {
                        setState(() => _loading = true);
                        _load();
                      },
                      child: Text(strings.text('retry')),
                    ),
                  ],
                ),
              ),
            )
          : RefreshIndicator(
              onRefresh: _load,
              child: _records.isEmpty
                  ? ListView(
                      children: const [
                        Padding(
                          padding: EdgeInsets.all(32),
                          child: Center(child: Text('Chưa có dữ liệu.')),
                        ),
                      ],
                    )
                  : ListView.separated(
                      padding: const EdgeInsets.all(16),
                      itemCount: _records.length,
                      separatorBuilder: (_, _) => const SizedBox(height: 8),
                      itemBuilder: (context, index) {
                        final record = Map<String, dynamic>.from(
                          _records[index] as Map,
                        );
                        if (_isServiceLogs) {
                          return _ServiceLogCard(
                            record: record,
                            onTap: () => _showRecord(record),
                          );
                        }
                        return Card(
                          child: ListTile(
                            title: Text(_recordTitle(record)),
                            subtitle: _isInventory
                                ? Text(
                                    'Tồn kho: ${record['stock_quantity'] ?? 0}',
                                  )
                                : Text(
                                    record['status']?.toString() ??
                                        record['created_at']?.toString() ??
                                        '',
                                  ),
                            onTap: () => _showRecord(record),
                            trailing: _isInventory
                                ? IconButton(
                                    tooltip: 'Cập nhật tồn kho',
                                    onPressed: () => _editQuantity(record),
                                    icon: const Icon(Icons.edit_outlined),
                                  )
                                : _canManage
                                ? Row(
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      IconButton(
                                        tooltip: 'Chỉnh sửa',
                                        onPressed: () => _saveRecord(record),
                                        icon: const Icon(Icons.edit_outlined),
                                      ),
                                      IconButton(
                                        tooltip: 'Xóa',
                                        onPressed: () => _deleteRecord(record),
                                        icon: const Icon(Icons.delete_outline),
                                      ),
                                    ],
                                  )
                                : const Icon(Icons.chevron_right),
                          ),
                        );
                      },
                    ),
            ),
    );
  }
}

class _ServiceLogCard extends StatelessWidget {
  const _ServiceLogCard({required this.record, required this.onTap});

  final Map<String, dynamic> record;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final vehicle = [
      record['vehicle_name']?.toString(),
      record['frame_number']?.toString(),
    ].whereType<String>().where((value) => value.isNotEmpty).join(' · ');
    final subtitle = [
      record['customer_name']?.toString(),
      if (vehicle.isNotEmpty) vehicle,
      record['completed_by_name']?.toString() ?? 'Chưa ghi nhận kỹ thuật viên',
    ].whereType<String>().join('\n');
    return Card(
      child: ListTile(
        leading: const CircleAvatar(child: Icon(Icons.build_outlined)),
        title: Text(record['service_type']?.toString() ?? 'Dịch vụ'),
        subtitle: Text(subtitle),
        isThreeLine: true,
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Text('${record['total_amount'] ?? 0} đ'),
            Text(
              _shortDate(record['completed_at']),
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
        onTap: onTap,
      ),
    );
  }

  String _shortDate(dynamic value) {
    final date = DateTime.tryParse(value?.toString() ?? '')?.toLocal();
    if (date == null) return '';
    return '${date.day.toString().padLeft(2, '0')}/'
        '${date.month.toString().padLeft(2, '0')}/${date.year}';
  }
}

class _ServiceLogInfo extends StatelessWidget {
  const _ServiceLogInfo({required this.label, required this.value});

  final String label;
  final String? value;

  @override
  Widget build(BuildContext context) {
    if (value == null || value!.trim().isEmpty) return const SizedBox.shrink();
    return ListTile(
      dense: true,
      contentPadding: EdgeInsets.zero,
      title: Text(label),
      subtitle: SelectableText(value!),
    );
  }
}

enum _RecordKind { store, part, serviceLog }

class _WorkspaceRecordDialog extends StatefulWidget {
  const _WorkspaceRecordDialog({required this.kind, this.record});

  final _RecordKind kind;
  final Map<String, dynamic>? record;

  @override
  State<_WorkspaceRecordDialog> createState() => _WorkspaceRecordDialogState();
}

class _WorkspaceRecordDialogState extends State<_WorkspaceRecordDialog> {
  final _formKey = GlobalKey<FormState>();
  late final Map<String, TextEditingController> _controllers;
  late String _storeStatus;
  late bool _priceIsEstimate;

  bool get _isStore => widget.kind == _RecordKind.store;
  bool get _isPart => widget.kind == _RecordKind.part;

  @override
  void initState() {
    super.initState();
    final record = widget.record ?? const <String, dynamic>{};
    final fields = _isStore
        ? const [
            'store_name',
            'brand',
            'address',
            'latitude',
            'longitude',
            'phone_number',
            'source_url',
            'map_url',
            'location_precision',
          ]
        : _isPart
        ? const ['part_name', 'brand', 'base_price', 'source_url', 'image_url']
        : const ['appointment_id', 'total_amount'];
    _controllers = {
      for (final field in fields)
        field: TextEditingController(text: _defaultValue(field, record[field])),
    };
    _storeStatus = record['status']?.toString() ?? 'OPEN';
    _priceIsEstimate = record['price_is_estimate'] == true;
  }

  String _defaultValue(String field, dynamic value) {
    if (value != null) return value.toString();
    return switch (field) {
      'brand' => 'Đa hãng',
      'latitude' => '10.7769',
      'longitude' => '106.7009',
      'location_precision' => 'approximate',
      'total_amount' => '0',
      _ => '',
    };
  }

  @override
  void dispose() {
    for (final controller in _controllers.values) {
      controller.dispose();
    }
    super.dispose();
  }

  String _label(String field) => switch (field) {
    'store_name' => 'Tên cửa hàng',
    'brand' => 'Hãng xe',
    'address' => 'Địa chỉ (TP. Hồ Chí Minh)',
    'latitude' => 'Vĩ độ',
    'longitude' => 'Kinh độ',
    'phone_number' => 'Số điện thoại',
    'source_url' => 'Nguồn tham khảo',
    'map_url' => 'Liên kết bản đồ',
    'location_precision' => 'Độ chính xác vị trí',
    'part_name' => 'Tên phụ tùng',
    'base_price' => 'Giá bán (đ)',
    'image_url' => 'Liên kết ảnh',
    'appointment_id' => 'Mã lịch hẹn',
    'total_amount' => 'Tổng tiền (đ)',
    _ => field,
  };

  String? _validate(String field, String? value) {
    final text = value?.trim() ?? '';
    final required = switch (field) {
      'store_name' || 'address' || 'part_name' || 'appointment_id' => true,
      'latitude' || 'longitude' || 'total_amount' => true,
      _ => false,
    };
    if (required && text.isEmpty) return 'Trường này là bắt buộc.';
    if (field == 'appointment_id' &&
        !RegExp(
          r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$',
        ).hasMatch(text)) {
      return 'Mã lịch hẹn phải là UUID hợp lệ.';
    }
    if (const {
      'latitude',
      'longitude',
      'base_price',
      'total_amount',
    }.contains(field)) {
      if (text.isEmpty && field == 'base_price') return null;
      final parsed = double.tryParse(text);
      if (parsed == null || parsed < 0) return 'Nhập số không âm hợp lệ.';
      if (field == 'latitude' && (parsed < 10.3 || parsed > 11.2)) {
        return 'Vĩ độ nằm ngoài khu vực TP. Hồ Chí Minh.';
      }
      if (field == 'longitude' && (parsed < 106.3 || parsed > 107.1)) {
        return 'Kinh độ nằm ngoài khu vực TP. Hồ Chí Minh.';
      }
    }
    return null;
  }

  void _save() {
    if (!_formKey.currentState!.validate()) return;
    final values = <String, dynamic>{};
    for (final entry in _controllers.entries) {
      final text = entry.value.text.trim();
      if (entry.key == 'latitude' ||
          entry.key == 'longitude' ||
          entry.key == 'total_amount') {
        values[entry.key] = double.parse(text);
      } else if (entry.key == 'base_price') {
        values[entry.key] = text.isEmpty ? null : double.parse(text);
      } else {
        values[entry.key] = text.isEmpty ? null : text;
      }
    }
    if (_isStore) values['status'] = _storeStatus;
    if (_isPart) values['price_is_estimate'] = _priceIsEstimate;
    if (widget.kind == _RecordKind.serviceLog && widget.record == null) {
      values['details'] = <dynamic>[];
    }
    Navigator.pop(context, values);
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(
      widget.record == null
          ? 'Thêm ${_isStore
                ? 'cửa hàng'
                : _isPart
                ? 'phụ tùng'
                : 'lịch sử dịch vụ'}'
          : 'Chỉnh sửa ${_isStore
                ? 'cửa hàng'
                : _isPart
                ? 'phụ tùng'
                : 'lịch sử dịch vụ'}',
    ),
    content: SizedBox(
      width: 460,
      child: Form(
        key: _formKey,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              for (final entry in _controllers.entries)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: TextFormField(
                    controller: entry.value,
                    keyboardType:
                        const {
                          'latitude',
                          'longitude',
                          'base_price',
                          'total_amount',
                        }.contains(entry.key)
                        ? const TextInputType.numberWithOptions(decimal: true)
                        : TextInputType.text,
                    maxLines: entry.key == 'address' ? 2 : 1,
                    decoration: InputDecoration(labelText: _label(entry.key)),
                    validator: (value) => _validate(entry.key, value),
                  ),
                ),
              if (_isStore)
                DropdownButtonFormField<String>(
                  initialValue: _storeStatus,
                  decoration: const InputDecoration(labelText: 'Trạng thái'),
                  items: const [
                    DropdownMenuItem(value: 'OPEN', child: Text('Đang mở')),
                    DropdownMenuItem(value: 'CLOSED', child: Text('Đóng cửa')),
                  ],
                  onChanged: (value) {
                    if (value != null) setState(() => _storeStatus = value);
                  },
                ),
              if (_isPart)
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('Giá tham khảo / ước tính'),
                  value: _priceIsEstimate,
                  onChanged: (value) =>
                      setState(() => _priceIsEstimate = value),
                ),
            ],
          ),
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(onPressed: _save, child: const Text('Lưu')),
    ],
  );
}

class _WorkspaceHero extends StatelessWidget {
  const _WorkspaceHero({required this.user, required this.strings});

  final UserModel user;
  final AppLocalizations strings;

  String get roleKey => switch (user.role) {
    'admin' => 'roleAdmin',
    'store_manager' => 'roleManager',
    'staff' => 'roleStaff',
    _ => 'roleUser',
  };

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.primary,
        borderRadius: BorderRadius.circular(22),
      ),
      child: Row(
        children: [
          const Icon(Icons.admin_panel_settings, color: Colors.white, size: 38),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  strings.text(roleKey),
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  user.email,
                  style: TextStyle(color: Colors.white.withValues(alpha: .8)),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
