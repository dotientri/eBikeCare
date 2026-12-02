import 'package:flutter/material.dart';
import 'package:frontend/features/vehicle/vehicle_catalog.dart';
import 'package:frontend/features/vehicle/vehicle_repository.dart';
import 'package:url_launcher/url_launcher.dart';

class VehiclesPage extends StatefulWidget {
  const VehiclesPage({
    required this.userId,
    required this.repository,
    super.key,
  });

  final String userId;
  final VehicleRepository repository;

  @override
  State<VehiclesPage> createState() => _VehiclesPageState();
}

class _VehiclesPageState extends State<VehiclesPage> {
  List<dynamic> vehicles = [];
  List<dynamic> reminders = [];
  bool loading = true;
  bool submitting = false;
  String? reminderError;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final result = await Future.wait([
        widget.repository.fetchByOwner(widget.userId),
        widget.repository.fetchReminders(widget.userId),
      ]);
      vehicles = result[0];
      reminders = result[1];
      reminderError = null;
    } catch (error) {
      reminderError = error.toString();
    }

    if (mounted) setState(() => loading = false);
  }

  Future<void> _addVehicle() async {
    final details = await showDialog<_VehicleDetails>(
      context: context,
      builder: (context) => const _VehicleDialog(),
    );
    if (details == null) return;

    setState(() => submitting = true);
    try {
      await widget.repository.create(
        ownerId: widget.userId,
        frameNumber: details.frameNumber,
        brand: details.brand,
        model: details.model,
        batteryHealth: details.batteryHealth,
        purchaseDate: details.purchaseDate,
        warrantyExpiry: details.warrantyExpiry,
        odometerKm: details.odometerKm,
      );
      await _load();
      _showMessage('Đã thêm xe vào hồ sơ bảo dưỡng.');
    } catch (error) {
      _showMessage('Không thêm được xe: $error');
    } finally {
      if (mounted) setState(() => submitting = false);
    }
  }

  Future<void> _addReminder(dynamic vehicle) async {
    final details = await showDialog<_ReminderDetails>(
      context: context,
      builder: (context) => const _ReminderDialog(),
    );
    if (details == null) return;

    try {
      await widget.repository.createReminder(
        ownerId: widget.userId,
        vehicleId: vehicle['id'].toString(),
        title: details.title,
        dueDate: details.dueDate,
        dueOdometerKm: details.dueOdometerKm,
      );
      await _load();
      _showMessage('Đã tạo nhắc lịch bảo dưỡng.');
    } catch (error) {
      _showMessage('Không tạo được nhắc lịch: $error');
    }
  }

  Future<void> _completeReminder(String reminderId) async {
    try {
      await widget.repository.completeReminder(
        reminderId: reminderId,
        ownerId: widget.userId,
      );
      await _load();
      _showMessage('Đã hoàn thành nhắc lịch.');
    } catch (error) {
      _showMessage('Không cập nhật được nhắc lịch: $error');
    }
  }

  Future<void> _updateOdometer(dynamic vehicle) async {
    final controller = TextEditingController(
      text: vehicle['odometer_km']?.toString() ?? '0',
    );
    final value = await showDialog<int>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Cập nhật số km'),
        content: TextField(
          controller: controller,
          autofocus: true,
          keyboardType: TextInputType.number,
          decoration: const InputDecoration(labelText: 'Số km hiện tại'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () {
              final parsed = int.tryParse(controller.text.trim());
              if (parsed == null || parsed < 0) return;
              Navigator.pop(context, parsed);
            },
            child: const Text('Lưu'),
          ),
        ],
      ),
    );
    controller.dispose();
    if (value == null) return;
    try {
      await widget.repository.updateOdometer(
        vehicleId: vehicle['id'].toString(),
        ownerId: widget.userId,
        odometerKm: value,
      );
      await _load();
    } catch (error) {
      _showMessage('Không cập nhật được số km: $error');
    }
  }

  Future<void> _showServiceHistory(dynamic vehicle) async {
    try {
      final history = await widget.repository.fetchServiceHistory(
        vehicle['id'].toString(),
      );
      if (!mounted) return;
      await showModalBottomSheet<void>(
        context: context,
        showDragHandle: true,
        builder: (context) => SafeArea(
          child: history.isEmpty
              ? const Padding(
                  padding: EdgeInsets.all(24),
                  child: Text('Chưa có lịch sử dịch vụ cho xe này.'),
                )
              : ListView(
                  shrinkWrap: true,
                  children: [
                    for (final appointment in history)
                      ListTile(
                        leading: const Icon(Icons.build_outlined),
                        title: Text(appointment['service_type'] ?? 'Bảo dưỡng'),
                        subtitle: Text(
                          '${_formatDate(appointment['schedule_time'])} · ${appointment['current_status']}',
                        ),
                      ),
                  ],
                ),
        ),
      );
    } catch (error) {
      _showMessage('Không tải được lịch sử dịch vụ: $error');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    if (loading) {
      return const Center(child: CircularProgressIndicator());
    }

    final activeReminders = reminders.where((reminder) {
      final vehicle = vehicles.firstWhere(
        (item) => item?['id']?.toString() == reminder['vehicle_id']?.toString(),
        orElse: () => null,
      );
      return vehicle != null && _isReminderDue(reminder, vehicle);
    }).length;

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          FilledButton.icon(
            onPressed: submitting ? null : _addVehicle,
            icon: const Icon(Icons.add),
            label: Text(submitting ? 'Đang lưu...' : 'Thêm xe điện'),
          ),
          if (reminderError != null)
            Padding(
              padding: const EdgeInsets.only(top: 12),
              child: Text('Không tải được nhắc lịch: $reminderError'),
            ),
          if (activeReminders > 0)
            Card(
              color: Theme.of(context).colorScheme.errorContainer,
              child: ListTile(
                leading: const Icon(Icons.notifications_active_outlined),
                title: Text('Có $activeReminders lịch bảo dưỡng đến hạn'),
                subtitle: const Text(
                  'Kiểm tra lịch nhắc trong hồ sơ xe bên dưới.',
                ),
              ),
            ),
          if (vehicles.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 48),
              child: Center(
                child: Text('Chưa có xe. Thêm xe để đặt lịch bảo dưỡng.'),
              ),
            ),
          ...vehicles.map((vehicle) {
            final vehicleReminders = reminders
                .where(
                  (reminder) =>
                      reminder['vehicle_id'].toString() ==
                      vehicle['id'].toString(),
                )
                .toList();
            return Card(
              margin: const EdgeInsets.only(top: 12),
              child: ExpansionTile(
                leading: const CircleAvatar(
                  child: Icon(Icons.electric_scooter),
                ),
                title: Text(
                  '${vehicle['vehicle_brand'] ?? 'Hãng khác'} ${vehicle['vehicle_model'] ?? ''}'
                      .trim(),
                ),
                subtitle: Text(
                  'Số khung: ${vehicle['frame_number']}\n'
                  'Pin: ${vehicle['battery_health'] ?? '--'}% · '
                  '${vehicle['odometer_km'] ?? 0} km',
                ),
                childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Ngày mua: ${_formatDate(vehicle['purchase_date'])}',
                        ),
                        Text(
                          'Bảo hành đến: ${_formatDate(vehicle['warranty_expiry'])}',
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Lịch nhắc bảo dưỡng',
                          style: Theme.of(context).textTheme.titleSmall,
                        ),
                      ],
                    ),
                  ),
                  if (vehicleReminders.isEmpty)
                    const ListTile(
                      dense: true,
                      title: Text('Chưa có lịch nhắc bảo dưỡng.'),
                    ),
                  for (final reminder in vehicleReminders)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: Icon(
                        reminder['is_completed'] == true
                            ? Icons.check_circle_outline
                            : _isReminderDue(reminder, vehicle)
                            ? Icons.warning_amber
                            : Icons.schedule,
                      ),
                      title: Text(reminder['title'] ?? 'Bảo dưỡng'),
                      subtitle: Text(
                        [
                          if (reminder['due_date'] != null)
                            'Ngày ${_formatDate(reminder['due_date'])}',
                          if (reminder['due_odometer_km'] != null)
                            '${reminder['due_odometer_km']} km',
                          if (reminder['is_completed'] == true)
                            'Đã hoàn thành'
                          else if (_isReminderDue(reminder, vehicle))
                            'Đến hạn',
                        ].join(' · '),
                      ),
                      trailing: reminder['is_completed'] == true
                          ? null
                          : IconButton(
                              tooltip: 'Hoàn thành',
                              onPressed: () =>
                                  _completeReminder(reminder['id'].toString()),
                              icon: const Icon(Icons.check),
                            ),
                    ),
                  Align(
                    alignment: Alignment.centerRight,
                    child: Wrap(
                      children: [
                        TextButton.icon(
                          onPressed: () => _showServiceHistory(vehicle),
                          icon: const Icon(Icons.history),
                          label: const Text('Lịch sử dịch vụ'),
                        ),
                        TextButton.icon(
                          onPressed: () => _updateOdometer(vehicle),
                          icon: const Icon(Icons.speed),
                          label: const Text('Cập nhật số km'),
                        ),
                        TextButton.icon(
                          onPressed: () => _addReminder(vehicle),
                          icon: const Icon(Icons.add_alert),
                          label: const Text('Thêm nhắc lịch'),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }
}

bool _isReminderDue(dynamic reminder, dynamic vehicle) {
  if (reminder['is_completed'] == true) return false;
  final dueDate = DateTime.tryParse(reminder['due_date']?.toString() ?? '');
  final dueKm = reminder['due_odometer_km'] as int?;
  final currentKm = (vehicle['odometer_km'] as num?)?.toInt() ?? 0;
  return (dueDate != null && !dueDate.isAfter(DateTime.now())) ||
      (dueKm != null && currentKm >= dueKm);
}

String _formatDate(dynamic value) {
  if (value == null) return 'Chưa cập nhật';
  final date = DateTime.tryParse(value.toString());
  if (date == null) return 'Chưa cập nhật';
  return '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';
}

class _VehicleDetails {
  const _VehicleDetails({
    required this.frameNumber,
    required this.brand,
    required this.model,
    required this.batteryHealth,
    required this.odometerKm,
    this.purchaseDate,
    this.warrantyExpiry,
  });

  final String frameNumber;
  final String brand;
  final String model;
  final int batteryHealth;
  final int odometerKm;
  final DateTime? purchaseDate;
  final DateTime? warrantyExpiry;
}

class _VehicleDialog extends StatefulWidget {
  const _VehicleDialog();

  @override
  State<_VehicleDialog> createState() => _VehicleDialogState();
}

class _VehicleDialogState extends State<_VehicleDialog> {
  final _frameController = TextEditingController();
  final _batteryController = TextEditingController(text: '100');
  final _odometerController = TextEditingController(text: '0');
  String _selectedBrand = vehicleBrands.first;
  late String _selectedModel = _modelsForBrand.first.model;
  DateTime? _purchaseDate;
  DateTime? _warrantyExpiry;

  @override
  void dispose() {
    _frameController.dispose();
    _batteryController.dispose();
    _odometerController.dispose();
    super.dispose();
  }

  Future<DateTime?> _pickDate(DateTime? current) => showDatePicker(
    context: context,
    initialDate: current ?? DateTime.now(),
    firstDate: DateTime(2000),
    lastDate: DateTime.now().add(const Duration(days: 365 * 15)),
  );

  List<VehicleCatalogItem> get _modelsForBrand => featuredElectricBikes
      .where((item) => item.brand == _selectedBrand)
      .toList();

  Future<void> _openPriceSource() async {
    final model = _modelsForBrand.firstWhere(
      (item) => item.model == _selectedModel,
    );
    final opened = await launchUrl(
      Uri.parse(model.sourceUrl),
      mode: LaunchMode.externalApplication,
    );
    if (!opened && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Không mở được trang hãng xe.')),
      );
    }
  }

  void _submit() {
    final frame = _frameController.text.trim();
    final battery = int.tryParse(_batteryController.text.trim());
    final odometer = int.tryParse(_odometerController.text.trim());
    if (frame.isEmpty ||
        battery == null ||
        battery < 0 ||
        battery > 100 ||
        odometer == null ||
        odometer < 0) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Kiểm tra thông tin xe và số liệu đã nhập.'),
        ),
      );
      return;
    }
    Navigator.pop(
      context,
      _VehicleDetails(
        frameNumber: frame,
        brand: _selectedBrand,
        model: _selectedModel,
        batteryHealth: battery,
        odometerKm: odometer,
        purchaseDate: _purchaseDate,
        warrantyExpiry: _warrantyExpiry,
      ),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Hồ sơ xe máy điện'),
    content: SingleChildScrollView(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          TextField(
            controller: _frameController,
            decoration: const InputDecoration(labelText: 'Số khung xe'),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            initialValue: _selectedBrand,
            decoration: const InputDecoration(labelText: 'Hãng xe'),
            items: [
              for (final brand in vehicleBrands)
                DropdownMenuItem(value: brand, child: Text(brand)),
            ],
            onChanged: (brand) {
              if (brand == null) return;
              setState(() {
                _selectedBrand = brand;
                _selectedModel = _modelsForBrand.first.model;
              });
            },
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            initialValue: _selectedModel,
            decoration: const InputDecoration(labelText: 'Mẫu xe'),
            items: [
              for (final model in _modelsForBrand)
                DropdownMenuItem(value: model.model, child: Text(model.model)),
            ],
            onChanged: (model) {
              if (model != null) setState(() => _selectedModel = model);
            },
          ),
          const SizedBox(height: 4),
          Text(
            'Giá xe hãng công bố: ${_modelsForBrand.firstWhere((item) => item.model == _selectedModel).price}',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton(
              onPressed: _openPriceSource,
              child: const Text('Xem nguồn giá từ hãng'),
            ),
          ),
          Text(
            'Giá công bố ngày $vehiclePricesCheckedAt; có thể thay đổi.',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _batteryController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Tình trạng pin (%)'),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _odometerController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Số km hiện tại'),
          ),
          const SizedBox(height: 12),
          OutlinedButton(
            onPressed: () async {
              final date = await _pickDate(_purchaseDate);
              if (date != null) setState(() => _purchaseDate = date);
            },
            child: Text(
              _purchaseDate == null
                  ? 'Ngày mua'
                  : 'Ngày mua: ${_formatDate(_purchaseDate)}',
            ),
          ),
          OutlinedButton(
            onPressed: () async {
              final date = await _pickDate(_warrantyExpiry);
              if (date != null) setState(() => _warrantyExpiry = date);
            },
            child: Text(
              _warrantyExpiry == null
                  ? 'Ngày hết hạn bảo hành'
                  : 'Bảo hành đến: ${_formatDate(_warrantyExpiry)}',
            ),
          ),
        ],
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(onPressed: _submit, child: const Text('Lưu xe')),
    ],
  );
}

class _ReminderDetails {
  const _ReminderDetails({
    required this.title,
    this.dueDate,
    this.dueOdometerKm,
  });

  final String title;
  final DateTime? dueDate;
  final int? dueOdometerKm;
}

class _ReminderDialog extends StatefulWidget {
  const _ReminderDialog();

  @override
  State<_ReminderDialog> createState() => _ReminderDialogState();
}

class _ReminderDialogState extends State<_ReminderDialog> {
  final _titleController = TextEditingController(text: 'Bảo dưỡng định kỳ');
  final _odometerController = TextEditingController();
  DateTime? _dueDate;

  @override
  void dispose() {
    _titleController.dispose();
    _odometerController.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final date = await showDatePicker(
      context: context,
      initialDate: DateTime.now().add(const Duration(days: 30)),
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365 * 5)),
    );
    if (date != null) setState(() => _dueDate = date);
  }

  void _submit() {
    final title = _titleController.text.trim();
    final odometer = int.tryParse(_odometerController.text.trim());
    if (title.length < 2 ||
        (_odometerController.text.trim().isNotEmpty &&
            (odometer == null || odometer < 0)) ||
        (_dueDate == null && odometer == null)) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Nhập tên và ít nhất ngày hoặc số km cần nhắc.'),
        ),
      );
      return;
    }
    Navigator.pop(
      context,
      _ReminderDetails(
        title: title,
        dueDate: _dueDate,
        dueOdometerKm: odometer,
      ),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Nhắc lịch bảo dưỡng'),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        TextField(
          controller: _titleController,
          decoration: const InputDecoration(labelText: 'Nội dung'),
        ),
        const SizedBox(height: 12),
        OutlinedButton.icon(
          onPressed: _pickDate,
          icon: const Icon(Icons.calendar_today),
          label: Text(
            _dueDate == null ? 'Chọn ngày nhắc' : _formatDate(_dueDate),
          ),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _odometerController,
          keyboardType: TextInputType.number,
          decoration: const InputDecoration(
            labelText: 'Hoặc nhắc khi đạt số km',
          ),
        ),
      ],
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(onPressed: _submit, child: const Text('Tạo nhắc lịch')),
    ],
  );
}
