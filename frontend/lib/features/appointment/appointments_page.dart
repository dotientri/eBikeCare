import 'dart:async';

import 'package:flutter/material.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/core/data/public_image_url.dart';
import 'package:frontend/features/appointment/appointment_repository.dart';

class AppointmentsPage extends StatefulWidget {
  const AppointmentsPage({
    required this.userId,
    required this.repository,
    super.key,
  });

  final String userId;
  final AppointmentRepository repository;

  @override
  State<AppointmentsPage> createState() => _AppointmentsPageState();
}

class _AppointmentsPageState extends State<AppointmentsPage> {
  List<dynamic> appointments = [];
  bool loading = true;
  bool submitting = false;
  String? loadError;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      appointments = await widget.repository.fetchByUser(widget.userId);
      loadError = null;
    } catch (error) {
      loadError = localizedError(error, AppLocalizations.of(context));
    }

    if (mounted) setState(() => loading = false);
  }

  Future<void> _bookAppointment() async {
    List<dynamic> stores;
    List<dynamic> vehicles;
    try {
      final result = await Future.wait([
        widget.repository.fetchStores(),
        widget.repository.fetchVehicles(widget.userId),
      ]);
      stores = result[0];
      vehicles = result[1];
    } catch (error) {
      _showMessage(AppLocalizations.of(context).text('bookingDataFailed'));
      return;
    }
    if (!mounted) return;
    if (stores.isEmpty || vehicles.isEmpty) {
      _showMessage(
        vehicles.isEmpty
            ? AppLocalizations.of(context).text('registerBikeFirst')
            : AppLocalizations.of(context).text('noOpenCenter'),
      );
      return;
    }

    final serviceBrands = stores
        .map((store) => store['brand']?.toString())
        .whereType<String>()
        .toSet();
    final bookableVehicles = vehicles
        .where(
          (vehicle) =>
              serviceBrands.contains('Đa hãng') ||
              serviceBrands.contains(vehicle['vehicle_brand']),
        )
        .toList();
    if (bookableVehicles.isEmpty) {
      _showMessage(AppLocalizations.of(context).text('noCenterForBike'));
      return;
    }

    final booking = await showDialog<_BookingDetails>(
      context: context,
      builder: (context) =>
          _BookingDialog(stores: stores, vehicles: bookableVehicles),
    );
    if (booking == null) return;

    setState(() => submitting = true);
    try {
      await widget.repository.create(
        userId: widget.userId,
        storeId: booking.storeId,
        vehicleId: booking.vehicleId,
        scheduleTime: booking.scheduleTime,
        serviceType: booking.serviceType,
        odometerKm: booking.odometerKm,
        notes: booking.notes,
      );
      await _load();
      _showMessage(AppLocalizations.of(context).text('bookingSuccess'));
    } catch (error) {
      _showMessage(AppLocalizations.of(context).text('bookingFailed'));
    } finally {
      if (mounted) setState(() => submitting = false);
    }
  }

  Future<void> _decideQuote(String appointmentId, bool approved) async {
    try {
      await widget.repository.decideQuote(
        appointmentId: appointmentId,
        approved: approved,
      );
      await _load();
      _showMessage(
        AppLocalizations.of(context)
            .text(approved ? 'quoteAccepted' : 'quoteDeclined'),
      );
    } catch (error) {
      _showMessage(AppLocalizations.of(context).text('quoteUpdateFailed'));
    }
  }

  Future<void> _showInvoice(String appointmentId) async {
    try {
      final invoice = await widget.repository.fetchInvoice(appointmentId);
      if (!mounted) return;
      await showDialog<void>(
        context: context,
        builder: (context) => _InvoicePaymentDialog(
          repository: widget.repository,
          appointmentId: appointmentId,
          invoice: Map<String, dynamic>.from(invoice),
        ),
      );
    } catch (error) {
      _showMessage(
        error.toString().contains('invoice_not_available')
            ? 'Hóa đơn sẽ có sau khi hoàn tất dịch vụ.'
            : 'Không tải được hóa đơn: $error',
      );
    }
  }

  Future<void> _showEvidence(String appointmentId) async {
    try {
      final evidence = await widget.repository.fetchEvidence(appointmentId);
      if (!mounted) return;
      await showModalBottomSheet<void>(
        context: context,
        showDragHandle: true,
        builder: (context) => SafeArea(
          child: evidence.isEmpty
              ? Padding(
                  padding: const EdgeInsets.all(24),
                  child: Text(
                    AppLocalizations.of(context).text('evidenceEmpty'),
                  ),
                )
              : ListView(
                  shrinkWrap: true,
                  children: [
                    for (final item in evidence)
                      Builder(
                        builder: (context) {
                          final imageUrl = publicImageUrl(
                            widget.repository.apiClient.baseUrl,
                            item['photo_url'],
                          );
                          return ListTile(
                            leading: SizedBox(
                              width: 64,
                              height: 64,
                              child: imageUrl == null
                                  ? const Icon(Icons.broken_image_outlined)
                                  : Image.network(
                                      imageUrl,
                                      fit: BoxFit.cover,
                                      errorBuilder:
                                          (context, error, stackTrace) =>
                                              const Icon(
                                                Icons.broken_image_outlined,
                                              ),
                                    ),
                            ),
                            title: Text(
                              item['part_name']?.toString() ??
                                  'Cập nhật sửa chữa',
                            ),
                            subtitle: Text(
                              item['uploaded_at']?.toString() ?? '',
                            ),
                            onTap: imageUrl == null
                                ? null
                                : () => showDialog<void>(
                                    context: context,
                                    builder: (context) => Dialog(
                                      child: InteractiveViewer(
                                        child: Image.network(
                                          imageUrl,
                                          errorBuilder:
                                              (context, error, stackTrace) =>
                                                  const Padding(
                                                    padding: EdgeInsets.all(24),
                                                    child: Text(
                                                      'Không tải được ảnh minh chứng.',
                                                    ),
                                                  ),
                                        ),
                                      ),
                                    ),
                                  ),
                          );
                        },
                      ),
                  ],
                ),
        ),
      );
    } catch (error) {
      _showMessage(AppLocalizations.of(context).text('evidenceLoadFailed'));
    }
  }

  Future<void> _showAppointmentDetails(Map<String, dynamic> item) async {
    final strings = AppLocalizations.of(context);
    try {
      final details = await Future.wait([
        widget.repository.fetchDetails(item['id'].toString()),
        widget.repository.fetchVehicle(item['vehicle_id'].toString()),
        widget.repository.fetchStore(item['store_id'].toString()),
      ]);
      if (!mounted) return;
      final appointment = details[0];
      final vehicle = details[1];
      final store = details[2];
      await showModalBottomSheet<void>(
        context: context,
        isScrollControlled: true,
        useSafeArea: true,
        showDragHandle: true,
        builder: (context) => FractionallySizedBox(
          heightFactor: .82,
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 680),
              child: ListView(
                padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
                children: [
                  Text(
                    strings.text('appointmentDetails'),
                    style: Theme.of(context).textTheme.headlineSmall
                        ?.copyWith(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 12),
                  _AppointmentDetailRow(
                    icon: Icons.build_outlined,
                    label: strings.text('service'),
                    value: appointment['service_type']?.toString() ?? '',
                  ),
                  _AppointmentDetailRow(
                    icon: Icons.event_outlined,
                    label: strings.text('scheduledAt'),
                    value: formatDate(appointment['schedule_time']),
                  ),
                  _AppointmentDetailRow(
                    icon: Icons.storefront_outlined,
                    label: strings.text('serviceCenter'),
                    value:
                        '${store['store_name'] ?? ''}\n${store['address'] ?? ''}',
                  ),
                  _AppointmentDetailRow(
                    icon: Icons.electric_scooter_outlined,
                    label: strings.text('vehicle'),
                    value:
                        '${vehicle['vehicle_brand'] ?? ''} ${vehicle['vehicle_model'] ?? ''}\n${vehicle['frame_number'] ?? ''}',
                  ),
                  if (appointment['odometer_km'] != null)
                    _AppointmentDetailRow(
                      icon: Icons.speed_outlined,
                      label: strings.text('currentOdometer'),
                      value: '${appointment['odometer_km']} km',
                    ),
                  if ((appointment['notes'] as String?)?.isNotEmpty == true)
                    _AppointmentDetailRow(
                      icon: Icons.notes_outlined,
                      label: strings.text('appointmentNotes'),
                      value: appointment['notes'],
                    ),
                  if (appointment['quote_amount'] != null)
                    _AppointmentDetailRow(
                      icon: Icons.receipt_long_outlined,
                      label: strings.text('quote'),
                      value:
                          '${_formatMoney(appointment['quote_amount'])}\n${strings.text('quoteStatus')}: ${_statusLabel(appointment['quote_status']?.toString() ?? 'NOT_SET')}',
                    ),
                  const SizedBox(height: 12),
                  FilledButton(
                    onPressed: () => Navigator.pop(context),
                    child: Text(strings.text('close')),
                  ),
                ],
              ),
            ),
          ),
        ),
      );
    } catch (error) {
      _showMessage(localizedError(error, strings));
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

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          FilledButton.icon(
            onPressed: submitting ? null : _bookAppointment,
            icon: submitting
                ? const SizedBox(
                    width: 18,
                    height: 18,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.add),
            label: const Text('Đặt lịch bảo dưỡng'),
          ),
          if (loadError != null)
            Padding(
              padding: const EdgeInsets.only(top: 16),
              child: Text(
                '${AppLocalizations.of(context).text('appointmentLoadFailed')} $loadError',
              ),
            ),
          if (appointments.isEmpty)
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 48),
              child: Center(child: Text('Bạn chưa có lịch hẹn nào.')),
            ),
          ...appointments.map((item) {
            final appointmentId = item['id'].toString();
            final status = item['current_status']?.toString() ?? 'PENDING';
            final quoteStatus = item['quote_status']?.toString() ?? 'NOT_SET';
            final time = item['schedule_time'];
            return Card(
              margin: const EdgeInsets.only(top: 12),
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const Icon(
                          Icons.event_available,
                          color: Color(0xfff16523),
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            item['service_type'] ?? 'Bảo dưỡng xe',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                        ),
                        Chip(label: Text(_statusLabel(status))),
                      ],
                    ),
                    Text(time == null ? '' : formatDate(time)),
                    Align(
                      alignment: Alignment.centerRight,
                      child: TextButton.icon(
                        onPressed: () => _showAppointmentDetails(
                          Map<String, dynamic>.from(item as Map),
                        ),
                        icon: const Icon(Icons.open_in_new),
                        label: Text(
                          AppLocalizations.of(context).text('viewDetails'),
                        ),
                      ),
                    ),
                    if (item['odometer_km'] != null)
                      Text('Số km hiện tại: ${item['odometer_km']} km'),
                    if ((item['notes'] as String?)?.isNotEmpty == true)
                      Text('Ghi chú: ${item['notes']}'),
                    if (item['quote_amount'] != null) ...[
                      const Divider(),
                      Text(
                        'Báo giá: ${_formatMoney(item['quote_amount'])}',
                        style: Theme.of(context).textTheme.titleSmall,
                      ),
                      if ((item['quote_notes'] as String?)?.isNotEmpty == true)
                        Text(item['quote_notes']),
                      if (quoteStatus == 'PENDING')
                        Wrap(
                          spacing: 8,
                          children: [
                            TextButton(
                              onPressed: () =>
                                  _decideQuote(appointmentId, false),
                              child: const Text('Từ chối'),
                            ),
                            FilledButton.tonal(
                              onPressed: () =>
                                  _decideQuote(appointmentId, true),
                              child: const Text('Chấp thuận báo giá'),
                            ),
                          ],
                        )
                      else
                        Text(
                          'Trạng thái báo giá: ${_statusLabel(quoteStatus)}',
                        ),
                    ],
                    const Divider(),
                    Wrap(
                      spacing: 8,
                      children: [
                        OutlinedButton.icon(
                          onPressed: () => _showEvidence(appointmentId),
                          icon: const Icon(Icons.photo_library_outlined),
                          label: const Text('Cập nhật sửa chữa'),
                        ),
                        OutlinedButton.icon(
                          onPressed: () => _showInvoice(appointmentId),
                          icon: const Icon(Icons.receipt_long_outlined),
                          label: const Text('Hóa đơn'),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}

class _AppointmentDetailRow extends StatelessWidget {
  const _AppointmentDetailRow({
    required this.icon,
    required this.label,
    required this.value,
  });

  final IconData icon;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => ListTile(
    contentPadding: EdgeInsets.zero,
    leading: Icon(icon, color: Theme.of(context).colorScheme.primary),
    title: Text(label),
    subtitle: Text(value),
  );
}

class _InvoicePaymentDialog extends StatefulWidget {
  const _InvoicePaymentDialog({
    required this.repository,
    required this.appointmentId,
    required this.invoice,
  });

  final AppointmentRepository repository;
  final String appointmentId;
  final Map<String, dynamic> invoice;

  @override
  State<_InvoicePaymentDialog> createState() => _InvoicePaymentDialogState();
}

class _InvoicePaymentDialogState extends State<_InvoicePaymentDialog> {
  Map<String, dynamic>? _payment;
  bool _loading = true;
  bool _submitting = false;
  bool _checking = false;
  String? _error;
  Timer? _paymentPoll;

  @override
  void initState() {
    super.initState();
    _loadPayment();
    _paymentPoll = Timer.periodic(const Duration(seconds: 6), (_) {
      if (_payment?['payment_method'] == 'SEPAY' &&
          _payment?['payment_status'] != 'PAID') {
        _loadPayment();
      }
    });
  }

  @override
  void dispose() {
    _paymentPoll?.cancel();
    super.dispose();
  }

  Future<void> _loadPayment() async {
    if (_checking || !mounted) return;
    _checking = true;
    try {
      final result = await widget.repository.fetchInvoicePayment(
        widget.appointmentId,
      );
      if (!mounted) return;
      setState(() {
        _payment = Map<String, dynamic>.from(result);
        _error = null;
        _loading = false;
        _checking = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _error = 'Không tải được trạng thái thanh toán: $error';
        _loading = false;
        _checking = false;
      });
    }
  }

  Future<void> _choosePayment(String method) async {
    if (_submitting) return;
    setState(() {
      _submitting = true;
      _error = null;
    });
    try {
      final result = await widget.repository.chooseInvoicePayment(
        appointmentId: widget.appointmentId,
        paymentMethod: method,
      );
      if (!mounted) return;
      setState(() => _payment = Map<String, dynamic>.from(result));
    } catch (error) {
      if (!mounted) return;
      setState(() => _error = 'Không chọn được phương thức thanh toán: $error');
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  Future<void> _simulateTestPayment() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Mô phỏng thanh toán thử?'),
        content: const Text(
          'Đây chỉ là kiểm thử cục bộ: không chuyển tiền, không gọi ngân hàng '
          'và không xác nhận giao dịch thật. Chỉ tiếp tục nếu bạn muốn kiểm tra '
          'luồng cập nhật trạng thái hóa đơn.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Xác nhận mô phỏng'),
          ),
        ],
      ),
    );
    if (confirmed != true || !mounted) return;
    setState(() {
      _submitting = true;
      _error = null;
    });
    try {
      final result = await widget.repository.settleTestPayment(
        widget.appointmentId,
      );
      if (!mounted) return;
      setState(() => _payment = Map<String, dynamic>.from(result));
    } catch (error) {
      if (!mounted) return;
      setState(() => _error = 'Không mô phỏng được thanh toán: $error');
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final payment = _payment;
    final isPaid = payment?['payment_status'] == 'PAID';
    final isSepay = payment?['payment_method'] == 'SEPAY';
    final qrUrl = payment?['qr_url']?.toString();

    return AlertDialog(
      title: const Text('Hóa đơn dịch vụ'),
      content: SizedBox(
        width: 420,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Mã hóa đơn: ${widget.invoice['invoice_number']}'),
              Text(
                'Tổng tiền: ${_formatMoney(widget.invoice['total_amount'])}',
              ),
              Text('Ngày lập: ${formatDate(widget.invoice['issued_at'])}'),
              const SizedBox(height: 16),
              if (_loading)
                const Center(child: CircularProgressIndicator())
              else if (isPaid)
                const ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(Icons.check_circle, color: Colors.green),
                  title: Text('Hóa đơn đã được thanh toán'),
                )
              else ...[
                const Text('Chọn phương thức thanh toán:'),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    OutlinedButton.icon(
                      onPressed: _submitting
                          ? null
                          : () => _choosePayment('CASH'),
                      icon: const Icon(Icons.payments_outlined),
                      label: const Text('Tiền mặt'),
                    ),
                    FilledButton.icon(
                      onPressed: _submitting
                          ? null
                          : () => _choosePayment('SEPAY'),
                      icon: const Icon(Icons.qr_code_2),
                      label: const Text('SePay / QR'),
                    ),
                  ],
                ),
                if (_submitting)
                  const Padding(
                    padding: EdgeInsets.only(top: 12),
                    child: LinearProgressIndicator(),
                  ),
                if (payment?['payment_method'] == 'CASH')
                  const Padding(
                    padding: EdgeInsets.only(top: 12),
                    child: Text(
                      'Bạn đã chọn tiền mặt. Hãy thanh toán tại quầy trung tâm; nhân viên sẽ xác nhận hóa đơn trên hệ thống.',
                    ),
                  ),
                if (isSepay) ...[
                  const SizedBox(height: 12),
                  if (payment?['payment_mode'] == 'TEST') ...[
                    const Card(
                      color: Color(0xfffff4d6),
                      child: Padding(
                        padding: EdgeInsets.all(12),
                        child: Text(
                          'TEST MODE — không tạo QR ngân hàng và không có tiền '
                          'thật được chuyển. Tạo phương thức thanh toán chỉ '
                          'đặt hóa đơn ở trạng thái chưa thanh toán. Nút bên '
                          'dưới mô phỏng một xác nhận để kiểm tra giao diện.',
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: _submitting ? null : _simulateTestPayment,
                        icon: const Icon(Icons.science_outlined),
                        label: const Text('Mô phỏng thanh toán thành công'),
                      ),
                    ),
                    const Text(
                      'Ở TEST MODE, trạng thái chỉ đổi sau khi người dùng xác '
                      'nhận mô phỏng này hoặc backend nhận được webhook thử '
                      'hợp lệ. Không thể dùng nút này khi PAYMENT_TEST_MODE tắt.',
                    ),
                  ] else ...[
                    const Text(
                      'Thanh toán thật: quét QR bằng ứng dụng ngân hàng, kiểm '
                      'tra số tiền và giữ nguyên nội dung chuyển khoản. QR '
                      'chỉ khởi tạo lệnh chuyển tiền; nó không tự trừ tiền '
                      'hay đánh dấu hóa đơn đã thanh toán.',
                    ),
                    const SizedBox(height: 8),
                    Text('Ngân hàng: ${payment?['bank_name'] ?? ''}'),
                    Text('Số tài khoản: ${payment?['account_number'] ?? ''}'),
                    Text('Chủ tài khoản: ${payment?['account_name'] ?? ''}'),
                    const Text('Nội dung chuyển khoản (không chỉnh sửa):'),
                    SelectableText(
                      payment?['transfer_reference']?.toString() ?? '',
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
                    if (qrUrl != null && qrUrl.isNotEmpty)
                      Center(
                        child: Padding(
                          padding: const EdgeInsets.all(8),
                          child: Image.network(
                            qrUrl,
                            width: 240,
                            height: 240,
                            errorBuilder: (context, error, stackTrace) =>
                                const Text('Không tải được mã QR.'),
                          ),
                        ),
                      )
                    else
                      const Padding(
                        padding: EdgeInsets.only(top: 8),
                        child: Text(
                          'SePay chưa được cấu hình đầy đủ. Vui lòng liên hệ cửa hàng.',
                        ),
                      ),
                    const Text(
                      'Chỉ cập nhật thành công sau khi backend nhận webhook '
                      'SePay đã xác thực chữ ký, đúng số tiền và đúng nội dung. '
                      'Nếu đã chuyển mà trạng thái chưa đổi, đợi webhook rồi '
                      'kiểm tra lại; không chuyển lần hai.',
                    ),
                    TextButton.icon(
                      onPressed: _loading || _checking ? null : _loadPayment,
                      icon: const Icon(Icons.refresh),
                      label: Text(
                        _checking
                            ? 'Đang kiểm tra...'
                            : 'Kiểm tra trạng thái thanh toán',
                      ),
                    ),
                  ],
                ],
              ],
              if (_error != null) ...[
                const SizedBox(height: 12),
                Text(
                  _error!,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              ],
            ],
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Đóng'),
        ),
      ],
    );
  }
}

class _BookingDetails {
  const _BookingDetails({
    required this.storeId,
    required this.vehicleId,
    required this.scheduleTime,
    required this.serviceType,
    required this.odometerKm,
    required this.notes,
  });

  final String storeId;
  final String vehicleId;
  final DateTime scheduleTime;
  final String serviceType;
  final int? odometerKm;
  final String notes;
}

class _BookingDialog extends StatefulWidget {
  const _BookingDialog({required this.stores, required this.vehicles});

  final List<dynamic> stores;
  final List<dynamic> vehicles;

  @override
  State<_BookingDialog> createState() => _BookingDialogState();
}

class _BookingDialogState extends State<_BookingDialog> {
  final _notesController = TextEditingController();
  final _odometerController = TextEditingController();
  late String _storeId;
  late String _vehicleId;
  String _serviceType = 'Bảo dưỡng định kỳ';
  DateTime _date = DateTime.now().add(const Duration(days: 1));
  TimeOfDay _time = const TimeOfDay(hour: 9, minute: 0);

  static const _serviceTypes = [
    'Bảo dưỡng định kỳ',
    'Kiểm tra tổng quát',
    'Kiểm tra pin',
    'Sửa chữa',
  ];

  List<dynamic> get _storesForVehicle {
    final vehicle = widget.vehicles.firstWhere(
      (item) => item['id'].toString() == _vehicleId,
    );
    return widget.stores
        .where(
          (store) =>
              store['brand'] == 'Đa hãng' ||
              store['brand'] == vehicle['vehicle_brand'],
        )
        .toList();
  }

  @override
  void initState() {
    super.initState();
    _vehicleId = widget.vehicles.first['id'].toString();
    _storeId = _storesForVehicle.first['id'].toString();
  }

  @override
  void dispose() {
    _notesController.dispose();
    _odometerController.dispose();
    super.dispose();
  }

  Future<void> _chooseDate() async {
    final strings = AppLocalizations.of(context);
    final date = await showDatePicker(
      context: context,
      initialDate: _date,
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365)),
      locale: strings.locale,
    );
    if (date != null) setState(() => _date = date);
  }

  Future<String?> _pickOption(
    String title,
    List<_PickerOption> options,
    String selected,
  ) => showModalBottomSheet<String>(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    builder: (context) => SafeArea(
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxHeight: MediaQuery.sizeOf(context).height * 0.65,
        ),
        child: ListView(
          shrinkWrap: true,
          padding: const EdgeInsets.fromLTRB(12, 4, 12, 20),
          children: [
            Padding(
              padding: const EdgeInsets.all(12),
              child: Text(title, style: Theme.of(context).textTheme.titleLarge),
            ),
            for (final option in options)
              ListTile(
                title: Text(option.title),
                subtitle: option.subtitle == null
                    ? null
                    : Text(option.subtitle!),
                trailing: option.value == selected
                    ? const Icon(Icons.check, color: Color(0xfff16523))
                    : null,
                onTap: () => Navigator.pop(context, option.value),
              ),
          ],
        ),
      ),
    ),
  );

  Future<void> _chooseVehicle() async {
    final selection = await _pickOption(
      AppLocalizations.of(context).text('chooseBike'),
      [
        for (final vehicle in widget.vehicles)
          _PickerOption(
            vehicle['id'].toString(),
            '${vehicle['vehicle_brand'] ?? 'Hãng khác'} ${vehicle['vehicle_model'] ?? ''}',
            vehicle['frame_number']?.toString(),
          ),
      ],
      _vehicleId,
    );
    if (selection == null || !mounted) return;
    setState(() {
      _vehicleId = selection;
      _storeId = _storesForVehicle.first['id'].toString();
    });
  }

  Future<void> _chooseStore() async {
    final selection = await _pickOption(
      AppLocalizations.of(context).text('chooseCenter'),
      [
        for (final store in _storesForVehicle)
          _PickerOption(
            store['id'].toString(),
            store['store_name']?.toString() ?? 'EV Care',
            store['address']?.toString(),
          ),
      ],
      _storeId,
    );
    if (selection != null && mounted) setState(() => _storeId = selection);
  }

  Future<void> _chooseService() async {
    final selection = await _pickOption(
      AppLocalizations.of(context).text('chooseService'),
      [for (final service in _serviceTypes) _PickerOption(service, service)],
      _serviceType,
    );
    if (selection != null && mounted) {
      setState(() => _serviceType = selection);
    }
  }

  Future<void> _chooseTime() async {
    final time = await showTimePicker(
      context: context,
      initialTime: _time,
      builder: (context, child) => Localizations.override(
        context: context,
        locale: AppLocalizations.of(context).locale,
        child: child!,
      ),
    );
    if (time != null) setState(() => _time = time);
  }

  void _submit() {
    final strings = AppLocalizations.of(context);
    final odometer = int.tryParse(_odometerController.text.trim());
    if (_odometerController.text.trim().isNotEmpty &&
        (odometer == null || odometer < 0)) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(strings.text('odometerValidation'))),
      );
      return;
    }
    final scheduleTime = DateTime(
      _date.year,
      _date.month,
      _date.day,
      _time.hour,
      _time.minute,
    );
    if (scheduleTime.isBefore(DateTime.now())) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(strings.text('futureDateValidation'))),
      );
      return;
    }
    Navigator.pop(
      context,
      _BookingDetails(
        storeId: _storeId,
        vehicleId: _vehicleId,
        scheduleTime: scheduleTime,
        serviceType: _serviceType,
        odometerKm: odometer,
        notes: _notesController.text,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final availableHeight =
        MediaQuery.sizeOf(context).height -
        MediaQuery.viewInsetsOf(context).vertical;
    return AlertDialog(
      insetPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
      title: Text(strings.text('bookingTitle')),
      content: SizedBox(
        width: 440,
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: (availableHeight - 180).clamp(80.0, 560.0),
          ),
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                _BookingPickerField(
                  label: strings.text('bookingVehicleLabel'),
                  value: _vehicleLabel,
                  onTap: _chooseVehicle,
                ),
                const SizedBox(height: 12),
                _BookingPickerField(
                  label: strings.text('bookingStoreLabel'),
                  value: _storeLabel,
                  onTap: _chooseStore,
                ),
                const SizedBox(height: 12),
                _BookingPickerField(
                  label: strings.text('chooseService'),
                  value: _serviceType,
                  onTap: _chooseService,
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: _chooseDate,
                        icon: const Icon(Icons.calendar_today),
                        label: Text(_shortDate(_date)),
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
                const SizedBox(height: 12),
                TextField(
                  controller: _odometerController,
                  key: const ValueKey('booking-odometer'),
                  keyboardType: TextInputType.number,
                  decoration: InputDecoration(
                    labelText: strings.text('bookingOdometer'),
                  ),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _notesController,
                  key: const ValueKey('booking-notes'),
                  maxLines: 2,
                  maxLength: 500,
                  decoration: InputDecoration(
                    labelText: strings.text('bookingNotes'),
                    hintText: strings.text('bookingNotesHint'),
                  ),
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
        FilledButton(onPressed: _submit, child: Text(strings.text('send'))),
      ],
    );
  }

  String get _vehicleLabel {
    final vehicle = widget.vehicles.firstWhere(
      (item) => item['id'].toString() == _vehicleId,
    );
    return '${vehicle['vehicle_brand'] ?? 'Hãng khác'} ${vehicle['vehicle_model'] ?? ''} · ${vehicle['frame_number']}';
  }

  String get _storeLabel {
    final store = _storesForVehicle.firstWhere(
      (item) => item['id'].toString() == _storeId,
    );
    return '${store['store_name'] ?? 'EV Care'} · ${store['address'] ?? ''}';
  }
}

class _PickerOption {
  const _PickerOption(this.value, this.title, [this.subtitle]);

  final String value;
  final String title;
  final String? subtitle;
}

class _BookingPickerField extends StatelessWidget {
  const _BookingPickerField({
    required this.label,
    required this.value,
    required this.onTap,
  });

  final String label;
  final String value;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => InputDecorator(
    key: ValueKey('booking-picker-$label'),
    decoration: InputDecoration(labelText: label),
    child: InkWell(
      onTap: onTap,
      child: Row(
        children: [
          Expanded(
            child: Text(value, maxLines: 1, overflow: TextOverflow.ellipsis),
          ),
          const Icon(Icons.arrow_drop_down),
        ],
      ),
    ),
  );
}

String _shortDate(DateTime date) =>
    '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';

String _formatMoney(dynamic value) {
  final amount = (value as num?)?.round();
  if (amount == null) return 'Chưa có báo giá';
  final digits = amount.toString();
  final grouped = digits.replaceAllMapped(
    RegExp(r'\B(?=(\d{3})+(?!\d))'),
    (match) => '.',
  );
  return '$grouped ₫';
}

String _statusLabel(String status) => switch (status) {
  'PENDING' => 'Chờ xác nhận',
  'IN_PROGRESS' => 'Đang sửa chữa',
  'WAITING_FOR_APPROVAL' => 'Chờ duyệt báo giá',
  'COMPLETED' => 'Hoàn tất',
  'CANCELLED' => 'Đã hủy',
  'NOT_SET' => 'Chưa có',
  'APPROVED' => 'Đã duyệt',
  'DECLINED' => 'Đã từ chối',
  _ => status,
};

String formatDate(dynamic value) {
  final parsed = DateTime.tryParse(value.toString());
  if (parsed == null) return value.toString();

  return '${parsed.day.toString().padLeft(2, '0')}/${parsed.month.toString().padLeft(2, '0')}/${parsed.year} '
      '${parsed.hour.toString().padLeft(2, '0')}:${parsed.minute.toString().padLeft(2, '0')}';
}
