import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/features/auth/user_model.dart';

class InventoryManagementPage extends StatefulWidget {
  const InventoryManagementPage({
    required this.apiClient,
    required this.user,
    super.key,
  });

  final ApiClient apiClient;
  final UserModel user;

  @override
  State<InventoryManagementPage> createState() =>
      _InventoryManagementPageState();
}

class _InventoryManagementPageState extends State<InventoryManagementPage> {
  List<dynamic> _stores = [];
  List<dynamic> _parts = [];
  List<Map<String, dynamic>> _inventory = [];
  String? _storeId;
  bool _loading = true;
  String? _error;

  bool get _isAdmin => widget.user.role == 'admin';
  bool get _canAdjust => _isAdmin || widget.user.role == 'store_manager';

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final results = await Future.wait([
        widget.apiClient.get('/stores/'),
        widget.apiClient.get('/parts/'),
      ]);
      _stores = List<dynamic>.from(results[0]);
      _parts = List<dynamic>.from(results[1]);
      if (!_isAdmin) {
        _stores.removeWhere(
          (store) => store['id']?.toString() != widget.user.storeId,
        );
      }
      if (!_stores.any((store) => store['id']?.toString() == _storeId)) {
        _storeId = _stores.isEmpty ? null : _stores.first['id'].toString();
      }
      await _loadInventory();
    } catch (error) {
      _error = error.toString();
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _loadInventory() async {
    final storeId = _storeId;
    if (storeId == null) {
      _inventory = [];
      return;
    }
    final result = await widget.apiClient.get(
      '/store-inventory/store/$storeId',
    );
    final records = <String, Map<String, dynamic>>{
      for (final item in List<dynamic>.from(result))
        item['part_id'].toString(): Map<String, dynamic>.from(item as Map),
    };
    _inventory = [
      for (final part in _parts)
        {
          ...Map<String, dynamic>.from(part as Map),
          ...?records[part['id'].toString()],
          'part_id': part['id'].toString(),
          'part_name': part['part_name']?.toString() ?? 'Phụ tùng',
          'stock_quantity':
              records[part['id'].toString()]?['stock_quantity'] ?? 0,
          'inventory_id': records[part['id'].toString()]?['id'],
        },
    ];
  }

  Future<void> _selectStore(String? value) async {
    if (value == null) return;
    setState(() {
      _storeId = value;
      _loading = true;
      _error = null;
    });
    try {
      await _loadInventory();
    } catch (error) {
      _error = error.toString();
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _editQuantity(Map<String, dynamic> item) async {
    final controller = TextEditingController(
      text: item['stock_quantity'].toString(),
    );
    final formKey = GlobalKey<FormState>();
    final quantity = await showDialog<int>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Tồn kho: ${item['part_name']}'),
        content: Form(
          key: formKey,
          child: TextFormField(
            controller: controller,
            autofocus: true,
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
            child: const Text('Hủy'),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) {
                Navigator.pop(context, int.parse(controller.text.trim()));
              }
            },
            child: const Text('Lưu tồn kho'),
          ),
        ],
      ),
    );
    controller.dispose();
    if (quantity == null) return;

    try {
      final storeId = _storeId;
      if (storeId == null) throw StateError('store_required_for_inventory');
      if (item['inventory_id'] == null) {
        await widget.apiClient.post('/store-inventory/', {
          'store_id': storeId,
          'part_id': item['part_id'],
          'stock_quantity': quantity,
        });
      } else {
        await widget.apiClient.request(
          'PATCH',
          '/store-inventory/store/$storeId/part/${item['part_id']}?quantity=$quantity',
        );
      }
      await _loadInventory();
      if (mounted) {
        setState(() {});
        _showMessage('Đã cập nhật tồn kho.');
      }
    } catch (error) {
      _showMessage('Không cập nhật được tồn kho: $error');
    }
  }

  Future<void> _deleteInventory(Map<String, dynamic> item) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xóa dòng tồn kho?'),
        content: Text('Xóa ${item['part_name']} khỏi danh sách tồn kho?'),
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
      await widget.apiClient.request(
        'DELETE',
        '/store-inventory/${item['inventory_id']}',
      );
      await _loadInventory();
      if (mounted) setState(() {});
      _showMessage('Đã xóa dòng tồn kho.');
    } catch (error) {
      _showMessage('Không xóa được dòng tồn kho: $error');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  void _showPartDetails(Map<String, dynamic> item) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder: (context) => Padding(
        padding: const EdgeInsets.fromLTRB(20, 8, 20, 28),
        child: ListView(
          shrinkWrap: true,
          children: [
            Center(
              child: _inventoryPartImage(
                item['image_url'],
                width: 240,
                height: 190,
                fit: BoxFit.contain,
              ),
            ),
            const SizedBox(height: 16),
            Text(
              item['brand']?.toString() ?? 'EV Care',
              style: Theme.of(context).textTheme.labelLarge,
            ),
            Text(
              item['part_name']?.toString() ?? 'Phụ tùng',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text('Giá tham khảo: ${_formatInventoryPrice(item['base_price'])}'),
            Text('Tồn tại cửa hàng: ${item['stock_quantity']}'),
            if (item['source_url'] != null)
              SelectableText('Nguồn tham khảo: ${item['source_url']}'),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Phụ tùng và tồn kho')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
          ? Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text('Không tải được tồn kho: $_error'),
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: _load,
                      child: const Text('Thử lại'),
                    ),
                  ],
                ),
              ),
            )
          : _stores.isEmpty
          ? const Center(
              child: Text('Tài khoản chưa được gán cửa hàng đang hoạt động.'),
            )
          : RefreshIndicator(
              onRefresh: _load,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  if (_isAdmin)
                    DropdownButtonFormField<String>(
                      initialValue: _storeId,
                      decoration: const InputDecoration(labelText: 'Cửa hàng'),
                      items: [
                        for (final store in _stores)
                          DropdownMenuItem(
                            value: store['id'].toString(),
                            child: Text(
                              store['store_name']?.toString() ?? 'Cửa hàng',
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                      ],
                      onChanged: _selectStore,
                    ),
                  const SizedBox(height: 8),
                  Text(
                    '${_inventory.length} loại phụ tùng trong danh mục. Nhập tồn kho ban đầu hoặc điều chỉnh số lượng tại đây.',
                  ),
                  const Padding(
                    padding: EdgeInsets.only(top: 4, bottom: 8),
                    child: Text(
                      'Cảnh báo: hết hàng = 0; sắp hết = 1–5. Mức cảnh báo mặc định là 5 món.',
                    ),
                  ),
                  if (_inventory.isEmpty)
                    const Padding(
                      padding: EdgeInsets.all(24),
                      child: Center(child: Text('Chưa có danh mục phụ tùng.')),
                    ),
                  for (final item in _inventory)
                    Card(
                      child: ListTile(
                        leading: _inventoryPartImage(
                          item['image_url'],
                          width: 56,
                          height: 56,
                        ),
                        title: Text(item['part_name'].toString()),
                        subtitle: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Hãng: ${item['brand'] ?? 'Chưa xác định'} · '
                              'Tồn: ${item['stock_quantity']}',
                            ),
                            Text(
                              (item['stock_quantity'] as num).toInt() == 0
                                  ? 'Hết hàng'
                                  : (item['stock_quantity'] as num).toInt() <= 5
                                  ? 'Sắp hết · cần nhập thêm'
                                  : 'Còn hàng',
                              style: TextStyle(
                                color:
                                    (item['stock_quantity'] as num).toInt() <= 5
                                    ? Theme.of(context).colorScheme.error
                                    : Theme.of(context).colorScheme.primary,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ],
                        ),
                        onTap: () => _showPartDetails(item),
                        trailing: _canAdjust
                            ? Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  IconButton(
                                    tooltip: 'Cập nhật tồn kho',
                                    onPressed: () => _editQuantity(item),
                                    icon: const Icon(Icons.edit_outlined),
                                  ),
                                  if (_isAdmin && item['inventory_id'] != null)
                                    IconButton(
                                      tooltip: 'Xóa dòng tồn kho',
                                      onPressed: () => _deleteInventory(item),
                                      icon: const Icon(Icons.delete_outline),
                                    ),
                                ],
                              )
                            : const Icon(Icons.chevron_right),
                      ),
                    ),
                ],
              ),
            ),
    );
  }

  Widget _inventoryPartImage(
    dynamic value, {
    required double width,
    required double height,
    BoxFit fit = BoxFit.cover,
  }) {
    final uri = Uri.tryParse(value?.toString() ?? '');
    if (uri == null || uri.scheme != 'https' || uri.host.isEmpty) {
      return SizedBox(
        width: width,
        height: height,
        child: const Icon(Icons.build_circle_outlined, size: 36),
      );
    }
    return ClipRRect(
      borderRadius: BorderRadius.circular(10),
      child: Image.network(
        uri.toString(),
        width: width,
        height: height,
        fit: fit,
        errorBuilder: (context, error, stackTrace) => SizedBox(
          width: width,
          height: height,
          child: const Icon(Icons.broken_image_outlined, size: 32),
        ),
      ),
    );
  }

  String _formatInventoryPrice(dynamic value) {
    final amount = (value as num?)?.round();
    if (amount == null) return 'Liên hệ';
    final digits = amount.toString();
    return '${digits.replaceAllMapped(RegExp(r'\B(?=(\d{3})+(?!\d))'), (match) => '.')} đ';
  }
}
