import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/features/auth/user_model.dart';
import 'package:image_picker/image_picker.dart';

class ServiceOperationsPage extends StatefulWidget {
  const ServiceOperationsPage({
    required this.apiClient,
    required this.user,
    super.key,
  });

  final ApiClient apiClient;
  final UserModel user;

  @override
  State<ServiceOperationsPage> createState() => _ServiceOperationsPageState();
}

class _ServiceOperationsPageState extends State<ServiceOperationsPage> {
  List<dynamic> stores = [];
  List<dynamic> appointments = [];
  String? selectedStoreId;
  bool loading = true;
  String? loadError;

  bool get isAssignedStaff =>
      widget.user.role == 'staff' || widget.user.role == 'store_manager';

  @override
  void initState() {
    super.initState();
    _loadStores();
  }

  Future<void> _loadStores() async {
    try {
      final result = await widget.apiClient.get(
        isAssignedStaff ? '/stores/active' : '/stores/',
      );
      final available = List<dynamic>.from(result);
      if (isAssignedStaff) {
        available.removeWhere(
          (store) => store['id']?.toString() != widget.user.storeId,
        );
      }
      stores = available;
      if (!stores.any((store) => store['id']?.toString() == selectedStoreId)) {
        selectedStoreId = stores.isEmpty ? null : stores.first['id'].toString();
      }
      await _loadAppointments();
      loadError = null;
    } catch (error) {
      loadError = error.toString();
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> _loadAppointments() async {
    final storeId = selectedStoreId;
    if (storeId == null) {
      appointments = [];
      return;
    }
    final result = await widget.apiClient.get('/appointments/store/$storeId');
    appointments = List<dynamic>.from(result);
  }

  Future<void> _selectStore(String? storeId) async {
    if (storeId == null) return;
    setState(() {
      selectedStoreId = storeId;
      loading = true;
    });
    try {
      await _loadAppointments();
      loadError = null;
    } catch (error) {
      loadError = error.toString();
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> _setQuote(dynamic appointment) async {
    final quote = await showDialog<_QuoteDetails>(
      context: context,
      builder: (context) => const _QuoteDialog(),
    );
    if (quote == null) return;
    try {
      await widget.apiClient.request(
        'PUT',
        '/appointments/${appointment['id']}/quote',
        body: {'amount': quote.amount, 'notes': quote.notes},
      );
      await _loadAppointments();
      if (mounted) setState(() {});
    } catch (error) {
      _showMessage('Không cập nhật được báo giá: $error');
    }
  }

  Future<void> _completeRepair(dynamic appointment) async {
    final completion = await showDialog<_ServiceCompletionDraft>(
      context: context,
      builder: (context) => _FinalAmountDialog(
        apiClient: widget.apiClient,
        storeId: appointment['store_id'].toString(),
        suggestedAmount: appointment['quote_amount'],
      ),
    );
    if (completion == null) return;
    try {
      await widget.apiClient.post(
        '/appointments/${appointment['id']}/complete',
        {
          'total_amount': completion.totalAmount,
          'details': completion.parts,
          'diagnosis': completion.diagnosis,
          'work_performed': completion.workPerformed,
        },
      );
      await _loadAppointments();
      if (mounted) setState(() {});
    } catch (error) {
      _showMessage('Không cập nhật được trạng thái: $error');
    }
  }

  Future<void> _changeStatus(dynamic appointment) async {
    final current = appointment['current_status']?.toString() ?? 'PENDING';
    final nextStatus = switch (current) {
      'PENDING' => const ['IN_PROGRESS', 'CANCELLED'],
      'IN_PROGRESS' => const ['CANCELLED'],
      _ => const <String>[],
    };
    if (nextStatus.isEmpty) return;
    final selected = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Cập nhật trạng thái lịch'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Trạng thái hiện tại: ${_statusLabel(current)}'),
            const SizedBox(height: 12),
            for (final status in nextStatus)
              ListTile(
                leading: Icon(
                  status == 'CANCELLED'
                      ? Icons.cancel_outlined
                      : Icons.build_circle_outlined,
                ),
                title: Text(_statusLabel(status)),
                onTap: () => Navigator.pop(context, status),
              ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Đóng'),
          ),
        ],
      ),
    );
    if (selected == null) return;
    try {
      await widget.apiClient.request(
        'PATCH',
        '/appointments/${appointment['id']}/status?status=$selected',
      );
      await _loadAppointments();
      if (mounted) setState(() {});
      _showMessage('Đã cập nhật: ${_statusLabel(selected)}.');
    } catch (error) {
      _showMessage('Không cập nhật được trạng thái: $error');
    }
  }

  Future<void> _createAppointment() async {
    try {
      final results = await Future.wait([
        widget.apiClient.get('/users/'),
        widget.apiClient.get('/vehicles/'),
      ]);
      final users = List<dynamic>.from(results[0])
          .where((user) => user['role'] == 'user')
          .toList();
      final vehicles = List<dynamic>.from(results[1]);
      if (!mounted) return;
      if (users.isEmpty || vehicles.isEmpty || stores.isEmpty) {
        _showMessage('Cần có khách hàng, xe và cửa hàng đang mở để đặt lịch.');
        return;
      }
      final booking = await showDialog<_AppointmentDraft>(
        context: context,
        builder: (context) => _AdminAppointmentDialog(
          stores: stores,
          users: users,
          vehicles: vehicles,
        ),
      );
      if (booking == null) return;
      await widget.apiClient.post('/appointments/admin', {
        'customer_id': booking.customerId,
        'store_id': booking.storeId,
        'vehicle_id': booking.vehicleId,
        'schedule_time': booking.scheduleTime.toUtc().toIso8601String(),
        'service_type': booking.serviceType,
        'odometer_km': booking.odometerKm,
        'notes': booking.notes.isEmpty ? null : booking.notes,
      });
      await _loadAppointments();
      if (mounted) setState(() {});
      _showMessage('Đã tạo lịch bảo dưỡng.');
    } catch (error) {
      _showMessage('Không tạo được lịch bảo dưỡng: $error');
    }
  }

  Future<void> _editAppointment(dynamic appointment) async {
    final booking = await showDialog<_AppointmentDraft>(
      context: context,
      builder: (context) => _AdminAppointmentDialog(
        stores: stores,
        users: const [],
        vehicles: const [],
        appointment: Map<String, dynamic>.from(appointment as Map),
      ),
    );
    if (booking == null) return;
    try {
      await widget.apiClient.request(
        'PUT',
        '/appointments/${appointment['id']}',
        body: {
          'schedule_time': booking.scheduleTime.toUtc().toIso8601String(),
          'service_type': booking.serviceType,
          'odometer_km': booking.odometerKm,
          'notes': booking.notes.isEmpty ? null : booking.notes,
        },
      );
      await _loadAppointments();
      if (mounted) setState(() {});
      _showMessage('Đã cập nhật lịch bảo dưỡng.');
    } catch (error) {
      _showMessage('Không cập nhật được lịch bảo dưỡng: $error');
    }
  }

  Future<void> _deleteAppointment(dynamic appointment) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xóa lịch bảo dưỡng?'),
        content: const Text('Thao tác này không thể hoàn tác.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Xóa lịch'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;
    try {
      await widget.apiClient.request(
        'DELETE',
        '/appointments/${appointment['id']}',
      );
      await _loadAppointments();
      if (mounted) setState(() {});
      _showMessage('Đã xóa lịch bảo dưỡng.');
    } catch (error) {
      _showMessage('Không xóa được lịch bảo dưỡng: $error');
    }
  }

  Future<void> _confirmCashPayment(dynamic appointment) async {
    try {
      await widget.apiClient.request(
        'PATCH',
        '/invoices/appointment/${appointment['id']}/cash/confirm',
      );
      _showMessage('Đã xác nhận thu tiền mặt.');
    } catch (error) {
      _showMessage('Không xác nhận được tiền mặt: $error');
    }
  }

  Future<void> _uploadRepairEvidence(dynamic appointment) async {
    final source = await showDialog<ImageSource>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Thêm ảnh minh chứng'),
        actions: [
          TextButton.icon(
            onPressed: () => Navigator.pop(context, ImageSource.gallery),
            icon: const Icon(Icons.photo_library_outlined),
            label: const Text('Chọn từ thư viện'),
          ),
          TextButton.icon(
            onPressed: () => Navigator.pop(context, ImageSource.camera),
            icon: const Icon(Icons.photo_camera_outlined),
            label: const Text('Chụp ảnh'),
          ),
        ],
      ),
    );
    if (source == null || !mounted) return;

    try {
      final file = await ImagePicker().pickImage(
        source: source,
        imageQuality: 85,
        maxWidth: 1920,
      );
      if (file == null || !mounted) return;

      final partName = await showDialog<String>(
        context: context,
        builder: (context) {
          final controller = TextEditingController(text: 'Tổng quan sửa chữa');
          return AlertDialog(
            title: const Text('Tên phụ tùng / nội dung ảnh'),
            content: TextField(
              controller: controller,
              maxLength: 100,
              decoration: const InputDecoration(labelText: 'Tên phụ tùng'),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('Hủy'),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(context, controller.text.trim()),
                child: const Text('Tải ảnh lên'),
              ),
            ],
          );
        },
      );
      if (partName == null || partName.isEmpty || !mounted) return;

      final mimeType =
          file.mimeType ??
          switch (file.name.toLowerCase().split('.').last) {
            'jpg' || 'jpeg' => 'image/jpeg',
            'png' => 'image/png',
            'webp' => 'image/webp',
            'gif' => 'image/gif',
            _ => '',
          };
      if (!const {
        'image/jpeg',
        'image/png',
        'image/webp',
        'image/gif',
      }.contains(mimeType)) {
        _showMessage('Chỉ hỗ trợ ảnh JPEG, PNG, WebP hoặc GIF.');
        return;
      }

      await widget.apiClient.uploadFile(
        '/repair-evidences/upload',
        fields: {
          'appointment_id': appointment['id'].toString(),
          'part_name': partName,
        },
        bytes: await file.readAsBytes(),
        fileName: file.name,
        mimeType: mimeType,
      );
      await _loadAppointments();
      if (mounted) setState(() {});
      _showMessage('Đã tải ảnh minh chứng lên.');
    } catch (error) {
      _showMessage('Không tải được ảnh minh chứng: $error');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Quản lý lịch dịch vụ')),
    body: loading
        ? const Center(child: CircularProgressIndicator())
        : loadError != null
        ? Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Text('Không tải được dữ liệu: $loadError'),
            ),
          )
        : stores.isEmpty
        ? const Center(child: Text('Tài khoản chưa được gán cửa hàng.'))
        : RefreshIndicator(
            onRefresh: _loadStores,
            child: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                if (!isAssignedStaff)
                  DropdownButtonFormField<String>(
                    initialValue: selectedStoreId,
                    decoration: const InputDecoration(labelText: 'Cửa hàng'),
                    items: [
                      for (final store in stores)
                        DropdownMenuItem(
                          value: store['id'].toString(),
                          child: Text(
                            store['store_name']?.toString() ?? 'Cửa hàng',
                          ),
                        ),
                    ],
                    onChanged: _selectStore,
                  ),
                if (widget.user.role == 'admin') ...[
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    onPressed: _createAppointment,
                    icon: const Icon(Icons.add),
                    label: const Text('Tạo lịch bảo dưỡng'),
                  ),
                ],
                const SizedBox(height: 12),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          '5 trạng thái của lịch bảo dưỡng',
                          style: Theme.of(context).textTheme.titleSmall,
                        ),
                        const SizedBox(height: 8),
                        Wrap(
                          spacing: 6,
                          runSpacing: 4,
                          children: [
                            'PENDING',
                            'WAITING_FOR_APPROVAL',
                            'IN_PROGRESS',
                            'COMPLETED',
                            'CANCELLED',
                          ].map((status) => Chip(label: Text(status))).toList(),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 12),
                if (appointments.isEmpty)
                  const Padding(
                    padding: EdgeInsets.all(24),
                    child: Center(child: Text('Chưa có lịch dịch vụ.')),
                  ),
                for (final appointment in appointments)
                  Card(
                    child: ExpansionTile(
                      title: Text(
                        appointment['service_type'] ?? 'Kiểm tra tổng quát',
                      ),
                      subtitle: Text(
                        '${_statusLabel(appointment['current_status']?.toString() ?? '')} · '
                        '${_formatDate(appointment['schedule_time'])}',
                      ),
                      childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
                      children: [
                        Align(
                          alignment: Alignment.centerLeft,
                          child: Text(
                            'Khách hàng: ${appointment['customer_id']}\n'
                            'Xe: ${appointment['vehicle_id']}\n'
                            'Số km: ${appointment['odometer_km'] ?? 'Chưa cập nhật'}',
                          ),
                        ),
                        if (appointment['quote_amount'] != null)
                          Align(
                            alignment: Alignment.centerLeft,
                            child: Text(
                              'Báo giá: ${appointment['quote_amount']} đ · '
                              '${appointment['quote_status']}',
                            ),
                          ),
                        Wrap(
                          alignment: WrapAlignment.end,
                          children: [
                            if (widget.user.role == 'admin' &&
                                appointment['current_status'] == 'PENDING')
                              TextButton.icon(
                                onPressed: () => _editAppointment(appointment),
                                icon: const Icon(Icons.edit_calendar_outlined),
                                label: const Text('Sửa lịch'),
                              ),
                            if (widget.user.role == 'admin')
                              TextButton.icon(
                                onPressed: () =>
                                    _deleteAppointment(appointment),
                                icon: const Icon(Icons.delete_outline),
                                label: const Text('Xóa lịch'),
                              ),
                            if (appointment['current_status'] == 'PENDING' ||
                                appointment['current_status'] == 'IN_PROGRESS')
                              TextButton.icon(
                                onPressed: () => _changeStatus(appointment),
                                icon: const Icon(Icons.sync),
                                label: const Text('Cập nhật trạng thái'),
                              ),
                            if (appointment['quote_status'] != 'APPROVED' &&
                                appointment['current_status'] != 'COMPLETED' &&
                                appointment['current_status'] != 'CANCELLED')
                              TextButton.icon(
                                onPressed: () => _setQuote(appointment),
                                icon: const Icon(Icons.receipt_long),
                                label: const Text('Cập nhật báo giá'),
                              ),
                            if (appointment['current_status'] == 'IN_PROGRESS')
                              TextButton.icon(
                                onPressed: () => _completeRepair(appointment),
                                icon: const Icon(Icons.check_circle_outline),
                                label: const Text('Hoàn tất & lập hóa đơn'),
                              ),
                            if (appointment['current_status'] == 'COMPLETED')
                              TextButton.icon(
                                onPressed: () =>
                                    _confirmCashPayment(appointment),
                                icon: const Icon(Icons.payments_outlined),
                                label: const Text('Xác nhận đã thu tiền mặt'),
                              ),
                            if (appointment['current_status'] ==
                                    'IN_PROGRESS' ||
                                appointment['current_status'] == 'COMPLETED')
                              TextButton.icon(
                                onPressed: () =>
                                    _uploadRepairEvidence(appointment),
                                icon: const Icon(Icons.add_a_photo_outlined),
                                label: const Text('Thêm ảnh minh chứng'),
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
              ],
            ),
          ),
  );
}

class _QuoteDetails {
  const _QuoteDetails({required this.amount, required this.notes});

  final double amount;
  final String? notes;
}

class _QuoteDialog extends StatefulWidget {
  const _QuoteDialog();

  @override
  State<_QuoteDialog> createState() => _QuoteDialogState();
}

class _QuoteDialogState extends State<_QuoteDialog> {
  final _amount = TextEditingController();
  final _notes = TextEditingController();

  @override
  void dispose() {
    _amount.dispose();
    _notes.dispose();
    super.dispose();
  }

  void _submit() {
    final amount = double.tryParse(_amount.text.trim());
    if (amount == null || amount < 0) return;
    Navigator.pop(
      context,
      _QuoteDetails(amount: amount, notes: _notes.text.trim()),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Báo giá dịch vụ'),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        TextField(
          controller: _amount,
          keyboardType: const TextInputType.numberWithOptions(decimal: true),
          decoration: const InputDecoration(labelText: 'Chi phí (đ)'),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _notes,
          maxLines: 3,
          maxLength: 1000,
          decoration: const InputDecoration(labelText: 'Ghi chú báo giá'),
        ),
      ],
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(onPressed: _submit, child: const Text('Gửi báo giá')),
    ],
  );
}

class _FinalAmountDialog extends StatefulWidget {
  const _FinalAmountDialog({
    required this.apiClient,
    required this.storeId,
    required this.suggestedAmount,
  });

  final ApiClient apiClient;
  final String storeId;
  final dynamic suggestedAmount;

  @override
  State<_FinalAmountDialog> createState() => _FinalAmountDialogState();
}

class _FinalAmountDialogState extends State<_FinalAmountDialog> {
  late final TextEditingController _amount = TextEditingController(
    text: widget.suggestedAmount?.toString() ?? '',
  );
  final TextEditingController _diagnosis = TextEditingController();
  final TextEditingController _workPerformed = TextEditingController();
  final Map<String, TextEditingController> _quantities = {};
  List<Map<String, dynamic>> _parts = [];
  bool _loadingParts = true;
  String? _stockError;

  @override
  void initState() {
    super.initState();
    _loadParts();
  }

  Future<void> _loadParts() async {
    try {
      final results = await Future.wait([
        widget.apiClient.get('/parts/'),
        widget.apiClient.get('/store-inventory/store/${widget.storeId}'),
      ]);
      final stockByPart = {
        for (final item in List<dynamic>.from(results[1]))
          item['part_id'].toString(): Map<String, dynamic>.from(item as Map),
      };
      final parts = List<dynamic>.from(results[0]);
      _parts = [
        for (final raw in parts)
          if (stockByPart[raw['id'].toString()] != null)
            {
              ...Map<String, dynamic>.from(raw as Map),
              ...stockByPart[raw['id'].toString()]!,
            },
      ];
      for (final part in _parts) {
        _quantities[part['part_id'].toString()] = TextEditingController(
          text: '0',
        );
      }
      _stockError = null;
    } catch (error) {
      _stockError = 'Không tải được tồn kho cửa hàng: $error';
    }
    if (mounted) setState(() => _loadingParts = false);
  }

  @override
  void dispose() {
    _amount.dispose();
    _diagnosis.dispose();
    _workPerformed.dispose();
    for (final controller in _quantities.values) {
      controller.dispose();
    }
    super.dispose();
  }

  void _submit() {
    if (_loadingParts) {
      _showError('Đang tải tồn kho cửa hàng. Vui lòng đợi rồi thử lại.');
      return;
    }
    if (_stockError != null) {
      _showError(_stockError!);
      return;
    }
    final amount = double.tryParse(_amount.text.trim());
    if (amount == null || amount < 0) {
      _showError('Nhập tổng tiền hợp lệ.');
      return;
    }
    if (_diagnosis.text.trim().length < 5 ||
        _workPerformed.text.trim().length < 5) {
      _showError('Ghi chẩn đoán và công việc đã làm (ít nhất 5 ký tự).');
      return;
    }
    final parts = <Map<String, dynamic>>[];
    for (final part in _parts) {
      final partId = part['part_id'].toString();
      final quantity = int.tryParse(_quantities[partId]!.text.trim());
      final stock = (part['stock_quantity'] as num?)?.toInt() ?? 0;
      if (quantity == null || quantity < 0 || quantity > stock) {
        _showError('Số lượng phụ tùng không hợp lệ hoặc vượt tồn kho.');
        return;
      }
      if (quantity > 0) {
        parts.add({
          'part_id': partId,
          'quantity': quantity,
          'price_applied': part['base_price'] ?? 0,
        });
      }
    }
    Navigator.pop(
      context,
      _ServiceCompletionDraft(
        totalAmount: amount,
        parts: parts,
        diagnosis: _diagnosis.text.trim(),
        workPerformed: _workPerformed.text.trim(),
      ),
    );
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Hoàn tất dịch vụ'),
    content: SizedBox(
      width: 480,
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: _amount,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              decoration: const InputDecoration(
                labelText: 'Tổng tiền thực tế (đ)',
              ),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _diagnosis,
              maxLines: 2,
              maxLength: 1000,
              decoration: const InputDecoration(
                labelText: 'Chẩn đoán / tình trạng xe',
              ),
            ),
            TextField(
              controller: _workPerformed,
              maxLines: 3,
              maxLength: 2000,
              decoration: const InputDecoration(
                labelText: 'Công việc đã thực hiện',
              ),
            ),
            const SizedBox(height: 12),
            const Align(
              alignment: Alignment.centerLeft,
              child: Text(
                'Phụ tùng sử dụng (số lượng sẽ trừ khỏi kho khi lập hóa đơn):',
              ),
            ),
            if (_loadingParts)
              const Padding(
                padding: EdgeInsets.all(16),
                child: CircularProgressIndicator(),
              )
            else if (_stockError != null)
              Text(_stockError!)
            else if (_parts.isEmpty)
              const Padding(
                padding: EdgeInsets.all(12),
                child: Text('Cửa hàng chưa có phụ tùng tồn kho.'),
              )
            else
              for (final part in _parts)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  title: Text(part['part_name']?.toString() ?? 'Phụ tùng'),
                  subtitle: Text(
                    'Còn ${part['stock_quantity'] ?? 0} · '
                    '${part['base_price'] ?? 0} đ / món',
                  ),
                  trailing: SizedBox(
                    width: 72,
                    child: TextField(
                      controller: _quantities[part['part_id'].toString()],
                      keyboardType: TextInputType.number,
                      decoration: const InputDecoration(
                        labelText: 'SL',
                        isDense: true,
                      ),
                    ),
                  ),
                ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(onPressed: _submit, child: const Text('Lập hóa đơn')),
    ],
  );
}

class _ServiceCompletionDraft {
  const _ServiceCompletionDraft({
    required this.totalAmount,
    required this.parts,
    required this.diagnosis,
    required this.workPerformed,
  });

  final double totalAmount;
  final List<Map<String, dynamic>> parts;
  final String diagnosis;
  final String workPerformed;
}

class _AppointmentDraft {
  const _AppointmentDraft({
    required this.customerId,
    required this.storeId,
    required this.vehicleId,
    required this.scheduleTime,
    required this.serviceType,
    required this.odometerKm,
    required this.notes,
  });

  final String customerId;
  final String storeId;
  final String vehicleId;
  final DateTime scheduleTime;
  final String serviceType;
  final int? odometerKm;
  final String notes;
}

class _AdminAppointmentDialog extends StatefulWidget {
  const _AdminAppointmentDialog({
    required this.stores,
    required this.users,
    required this.vehicles,
    this.appointment,
  });

  final List<dynamic> stores;
  final List<dynamic> users;
  final List<dynamic> vehicles;
  final Map<String, dynamic>? appointment;

  @override
  State<_AdminAppointmentDialog> createState() =>
      _AdminAppointmentDialogState();
}

class _AdminAppointmentDialogState extends State<_AdminAppointmentDialog> {
  final _formKey = GlobalKey<FormState>();
  late final _service = TextEditingController(
    text:
        widget.appointment?['service_type']?.toString() ?? 'Bảo dưỡng định kỳ',
  );
  late final _notes = TextEditingController(
    text: widget.appointment?['notes']?.toString() ?? '',
  );
  late final _odometer = TextEditingController(
    text: widget.appointment?['odometer_km']?.toString() ?? '',
  );
  late DateTime _date =
      DateTime.tryParse(widget.appointment?['schedule_time']?.toString() ?? '')
          ?.toLocal() ??
      DateTime.now().add(const Duration(days: 1));
  late TimeOfDay _time = TimeOfDay.fromDateTime(_date);
  String? _customerId;
  String? _vehicleId;
  String? _storeId;

  bool get _editing => widget.appointment != null;

  List<dynamic> get _customerVehicles => widget.vehicles
      .where((vehicle) => vehicle['owner_id']?.toString() == _customerId)
      .toList();

  List<dynamic> get _compatibleStores {
    final selectedVehicles = _customerVehicles.where(
      (vehicle) => vehicle['id']?.toString() == _vehicleId,
    );
    if (selectedVehicles.isEmpty) return [];
    final brand = selectedVehicles.first['vehicle_brand']?.toString();
    return widget.stores.where((store) {
      final storeBrand = store['brand']?.toString() ?? '';
      return store['status'] == 'OPEN' &&
          (storeBrand.toLowerCase() == 'đa hãng' ||
              storeBrand.toLowerCase() == brand?.toLowerCase());
    }).toList();
  }

  @override
  void initState() {
    super.initState();
    final appointment = widget.appointment;
    if (appointment != null) {
      _customerId = appointment['customer_id']?.toString();
      _vehicleId = appointment['vehicle_id']?.toString();
      _storeId = appointment['store_id']?.toString();
    } else {
      _customerId = widget.users.isEmpty
          ? null
          : widget.users.first['id'].toString();
      final matchingVehicles = widget.vehicles.where(
        (vehicle) => vehicle['owner_id']?.toString() == _customerId,
      );
      if (matchingVehicles.isNotEmpty) {
        _vehicleId = matchingVehicles.first['id'].toString();
      }
      final stores = _compatibleStores;
      if (stores.isNotEmpty) _storeId = stores.first['id'].toString();
    }
  }

  @override
  void dispose() {
    _service.dispose();
    _notes.dispose();
    _odometer.dispose();
    super.dispose();
  }

  Future<void> _chooseDate() async {
    final selected = await showDatePicker(
      context: context,
      initialDate: _date.isBefore(DateTime.now()) ? DateTime.now() : _date,
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365)),
    );
    if (selected != null && mounted) setState(() => _date = selected);
  }

  Future<void> _chooseTime() async {
    final selected = await showTimePicker(context: context, initialTime: _time);
    if (selected != null && mounted) setState(() => _time = selected);
  }

  void _save() {
    if (!_formKey.currentState!.validate()) return;
    final scheduleTime = DateTime(
      _date.year,
      _date.month,
      _date.day,
      _time.hour,
      _time.minute,
    );
    if (scheduleTime.isBefore(DateTime.now())) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Chọn ngày giờ trong tương lai.')),
      );
      return;
    }
    if (!_editing &&
        (_customerId == null ||
            _vehicleId == null ||
            _storeId == null ||
            !_compatibleStores.any(
              (store) => store['id'].toString() == _storeId,
            ))) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Chọn khách hàng, xe và cửa hàng hợp lệ.'),
        ),
      );
      return;
    }
    Navigator.pop(
      context,
      _AppointmentDraft(
        customerId: _customerId ?? '',
        storeId: _storeId ?? '',
        vehicleId: _vehicleId ?? '',
        scheduleTime: scheduleTime,
        serviceType: _service.text.trim(),
        odometerKm: _odometer.text.trim().isEmpty
            ? null
            : int.parse(_odometer.text.trim()),
        notes: _notes.text.trim(),
      ),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(_editing ? 'Chỉnh sửa lịch bảo dưỡng' : 'Tạo lịch bảo dưỡng'),
    content: SizedBox(
      width: 480,
      child: Form(
        key: _formKey,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (!_editing) ...[
                DropdownButtonFormField<String>(
                  initialValue: _customerId,
                  decoration: const InputDecoration(labelText: 'Khách hàng'),
                  items: [
                    for (final user in widget.users)
                      DropdownMenuItem(
                        value: user['id'].toString(),
                        child: Text(
                          '${user['full_name']} · ${user['email']}',
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                  ],
                  validator: (value) =>
                      value == null ? 'Chọn khách hàng.' : null,
                  onChanged: (value) {
                    if (value == null) return;
                    setState(() {
                      _customerId = value;
                      final vehicles = _customerVehicles;
                      _vehicleId = vehicles.isEmpty
                          ? null
                          : vehicles.first['id'].toString();
                      final stores = _compatibleStores;
                      _storeId = stores.isEmpty
                          ? null
                          : stores.first['id'].toString();
                    });
                  },
                ),
                DropdownButtonFormField<String>(
                  initialValue:
                      _customerVehicles.any(
                        (vehicle) => vehicle['id'].toString() == _vehicleId,
                      )
                      ? _vehicleId
                      : null,
                  decoration: const InputDecoration(labelText: 'Xe'),
                  items: [
                    for (final vehicle in _customerVehicles)
                      DropdownMenuItem(
                        value: vehicle['id'].toString(),
                        child: Text(
                          '${vehicle['vehicle_brand']} ${vehicle['vehicle_model']} · ${vehicle['frame_number']}',
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                  ],
                  validator: (value) => value == null ? 'Chọn xe.' : null,
                  onChanged: (value) {
                    if (value == null) return;
                    setState(() {
                      _vehicleId = value;
                      final stores = _compatibleStores;
                      _storeId = stores.isEmpty
                          ? null
                          : stores.first['id'].toString();
                    });
                  },
                ),
                DropdownButtonFormField<String>(
                  initialValue:
                      _compatibleStores.any(
                        (store) => store['id'].toString() == _storeId,
                      )
                      ? _storeId
                      : null,
                  decoration: const InputDecoration(labelText: 'Cửa hàng'),
                  items: [
                    for (final store in _compatibleStores)
                      DropdownMenuItem(
                        value: store['id'].toString(),
                        child: Text(store['store_name'].toString()),
                      ),
                  ],
                  validator: (value) =>
                      value == null ? 'Chọn cửa hàng phù hợp.' : null,
                  onChanged: (value) => setState(() => _storeId = value),
                ),
              ],
              const SizedBox(height: 8),
              TextFormField(
                controller: _service,
                maxLength: 120,
                decoration: const InputDecoration(labelText: 'Loại dịch vụ'),
                validator: (value) => (value?.trim().length ?? 0) < 2
                    ? 'Nhập loại dịch vụ.'
                    : null,
              ),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _chooseDate,
                      icon: const Icon(Icons.calendar_today),
                      label: Text(_formatDate(_date)),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _chooseTime,
                      icon: const Icon(Icons.schedule),
                      label: Text(_time.format(context)),
                    ),
                  ),
                ],
              ),
              TextFormField(
                controller: _odometer,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Số km hiện tại'),
                validator: (value) {
                  final text = value?.trim() ?? '';
                  if (text.isEmpty) return null;
                  final number = int.tryParse(text);
                  return number == null || number < 0
                      ? 'Nhập số km không âm.'
                      : null;
                },
              ),
              TextFormField(
                controller: _notes,
                maxLength: 500,
                maxLines: 2,
                decoration: const InputDecoration(labelText: 'Ghi chú'),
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

String _statusLabel(String status) => switch (status) {
  'PENDING' => 'Chờ xác nhận',
  'WAITING_FOR_APPROVAL' => 'Chờ khách duyệt báo giá',
  'IN_PROGRESS' => 'Đang sửa chữa',
  'COMPLETED' => 'Hoàn tất',
  'CANCELLED' => 'Đã hủy',
  _ => status,
};

String _formatDate(dynamic value) {
  final date = DateTime.tryParse(value?.toString() ?? '');
  if (date == null) return 'Chưa có lịch';
  return '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';
}
