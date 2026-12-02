import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';

class UserManagementPage extends StatefulWidget {
  const UserManagementPage({
    required this.apiClient,
    required this.adminId,
    super.key,
  });

  final ApiClient apiClient;
  final String adminId;

  @override
  State<UserManagementPage> createState() => _UserManagementPageState();
}

class _UserManagementPageState extends State<UserManagementPage> {
  List<dynamic> _users = [];
  List<dynamic> _stores = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final results = await Future.wait([
        widget.apiClient.get('/users/'),
        widget.apiClient.get('/stores/'),
      ]);
      _users = List<dynamic>.from(results[0]);
      _stores = List<dynamic>.from(results[1]);
      _error = null;
    } catch (error) {
      _error = error.toString();
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _editUser([Map<String, dynamic>? user]) async {
    final values = await showDialog<Map<String, dynamic>>(
      context: context,
      builder: (context) => _UserEditorDialog(user: user, stores: _stores),
    );
    if (values == null) return;

    try {
      if (user == null) {
        await widget.apiClient.post('/users/', values);
      } else {
        await widget.apiClient.request(
          'PATCH',
          '/users/${user['id']}/management',
          body: values,
        );
      }
      await _load();
      _showMessage(
        user == null ? 'Đã tạo tài khoản.' : 'Đã cập nhật tài khoản.',
      );
    } catch (error) {
      _showMessage('Không lưu được tài khoản: $error');
    }
  }

  Future<void> _deleteUser(Map<String, dynamic> user) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xóa tài khoản?'),
        content: Text(
          'Xóa "${user['full_name']}"? Thao tác này không thể hoàn tác.',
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
      await widget.apiClient.request('DELETE', '/users/${user['id']}');
      await _load();
      _showMessage('Đã xóa tài khoản.');
    } catch (error) {
      _showMessage('Không xóa được tài khoản: $error');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return Scaffold(
        appBar: AppBar(title: const Text('Quản lý tài khoản')),
        body: Center(child: CircularProgressIndicator()),
      );
    }
    if (_error != null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Quản lý tài khoản')),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('Không tải được tài khoản: $_error'),
                const SizedBox(height: 12),
                FilledButton(onPressed: _load, child: const Text('Thử lại')),
              ],
            ),
          ),
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(title: const Text('Quản lý tài khoản')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => _editUser(),
        icon: const Icon(Icons.person_add_alt_1),
        label: const Text('Tạo tài khoản'),
      ),
      body: RefreshIndicator(
        onRefresh: _load,
        child: ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: _users.length,
          itemBuilder: (context, index) {
            final user = Map<String, dynamic>.from(_users[index] as Map);
            final role = user['role']?.toString() ?? 'user';
            String? storeName;
            for (final store in _stores) {
              if (store['id'] == user['store_id']) {
                storeName = store['store_name']?.toString();
                break;
              }
            }
            final subtitle = [
              user['email']?.toString() ?? '',
              _roleLabel(role),
              ?storeName,
            ].where((part) => part.isNotEmpty).join(' · ');
            final isSelf = user['id']?.toString() == widget.adminId;

            return Card(
              child: ListTile(
                leading: const CircleAvatar(child: Icon(Icons.person_outline)),
                title: Text(user['full_name']?.toString() ?? 'Người dùng'),
                subtitle: Text(subtitle),
                trailing: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      tooltip: 'Chỉnh sửa',
                      onPressed: () => _editUser(user),
                      icon: const Icon(Icons.edit_outlined),
                    ),
                    if (!isSelf)
                      IconButton(
                        tooltip: 'Xóa',
                        onPressed: () => _deleteUser(user),
                        icon: const Icon(Icons.delete_outline),
                      ),
                  ],
                ),
              ),
            );
          },
        ),
      ),
    );
  }

  String _roleLabel(String role) => switch (role) {
    'admin' => 'Quản trị viên',
    'store_manager' => 'Quản lý trung tâm',
    'staff' => 'Nhân viên',
    _ => 'Khách hàng',
  };
}

class _UserEditorDialog extends StatefulWidget {
  const _UserEditorDialog({required this.user, required this.stores});

  final Map<String, dynamic>? user;
  final List<dynamic> stores;

  @override
  State<_UserEditorDialog> createState() => _UserEditorDialogState();
}

class _UserEditorDialogState extends State<_UserEditorDialog> {
  final _formKey = GlobalKey<FormState>();
  late final _name = TextEditingController(
    text: widget.user?['full_name']?.toString() ?? '',
  );
  late final _email = TextEditingController(
    text: widget.user?['email']?.toString() ?? '',
  );
  late final _phone = TextEditingController(
    text: widget.user?['phone_number']?.toString() ?? '',
  );
  late final _password = TextEditingController();
  late String _role = widget.user?['role']?.toString() ?? 'user';
  String? _storeId;

  bool get _requiresStore => _role == 'staff' || _role == 'store_manager';

  @override
  void initState() {
    super.initState();
    _storeId = widget.user?['store_id']?.toString();
  }

  @override
  void dispose() {
    _name.dispose();
    _email.dispose();
    _phone.dispose();
    _password.dispose();
    super.dispose();
  }

  void _save() {
    if (!_formKey.currentState!.validate()) return;
    if (_requiresStore && _storeId == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Chọn trung tâm cho nhân viên.')),
      );
      return;
    }
    final values = <String, dynamic>{
      'full_name': _name.text.trim(),
      'email': _email.text.trim(),
      'phone_number': _phone.text.trim().isEmpty ? null : _phone.text.trim(),
      'role': _role,
      'store_id': _requiresStore ? _storeId : null,
    };
    if (widget.user == null) values['password'] = _password.text;
    Navigator.pop(context, values);
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.user == null ? 'Tạo tài khoản' : 'Chỉnh sửa tài khoản'),
    content: Form(
      key: _formKey,
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
              controller: _name,
              decoration: const InputDecoration(labelText: 'Họ và tên'),
              validator: (value) => (value?.trim().length ?? 0) < 2
                  ? 'Tên phải có ít nhất 2 ký tự.'
                  : null,
            ),
            TextFormField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(labelText: 'Email'),
              validator: (value) =>
                  RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
                      .hasMatch(value?.trim() ?? '')
                  ? null
                  : 'Email không hợp lệ.',
            ),
            TextFormField(
              controller: _phone,
              keyboardType: TextInputType.phone,
              decoration: const InputDecoration(labelText: 'Số điện thoại'),
              validator: (value) {
                final phone = value?.trim() ?? '';
                if (phone.isEmpty) return null;
                if (phone.length < 8 || !RegExp(r'^\+?\d+$').hasMatch(phone)) {
                  return 'Số điện thoại không hợp lệ.';
                }
                return null;
              },
            ),
            if (widget.user == null)
              TextFormField(
                controller: _password,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'Mật khẩu tạm thời',
                ),
                validator: (value) => (value?.length ?? 0) < 8
                    ? 'Mật khẩu cần ít nhất 8 ký tự.'
                    : null,
              ),
            const SizedBox(height: 8),
            DropdownButtonFormField<String>(
              initialValue: _role,
              decoration: const InputDecoration(labelText: 'Vai trò'),
              items: const [
                DropdownMenuItem(value: 'user', child: Text('Khách hàng')),
                DropdownMenuItem(value: 'staff', child: Text('Nhân viên')),
                DropdownMenuItem(
                  value: 'store_manager',
                  child: Text('Quản lý trung tâm'),
                ),
                DropdownMenuItem(value: 'admin', child: Text('Quản trị viên')),
              ],
              onChanged: (role) {
                if (role != null) setState(() => _role = role);
              },
            ),
            if (_requiresStore) ...[
              const SizedBox(height: 12),
              DropdownButtonFormField<String>(
                initialValue:
                    widget.stores.any(
                      (store) => store['id'].toString() == _storeId,
                    )
                    ? _storeId
                    : null,
                decoration: const InputDecoration(labelText: 'Trung tâm'),
                items: [
                  for (final store in widget.stores)
                    DropdownMenuItem(
                      value: store['id'].toString(),
                      child: Text(
                        store['store_name']?.toString() ?? 'Trung tâm',
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                ],
                onChanged: (storeId) => setState(() => _storeId = storeId),
              ),
            ],
          ],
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
