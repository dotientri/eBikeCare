import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:latlong2/latlong.dart';
import 'package:url_launcher/url_launcher.dart';

class ServiceCenter {
  const ServiceCenter({
    required this.brand,
    required this.name,
    required this.address,
    required this.precision,
    required this.sourceUrl,
    required this.mapUrl,
    required this.phone,
    this.latitude,
    this.longitude,
  });

  factory ServiceCenter.fromJson(Map<String, dynamic> json) {
    final name = json['store_name']?.toString() ?? '';
    final address = json['address']?.toString() ?? '';
    return ServiceCenter(
      brand: json['brand']?.toString() ?? 'Hãng khác',
      name: name,
      address: address,
      precision: json['location_precision']?.toString() ?? 'unknown',
      sourceUrl: json['source_url']?.toString() ?? '',
      mapUrl:
          json['map_url']?.toString() ??
          Uri.https('www.google.com', '/maps/search/', {
            'api': '1',
            'query': '$name $address',
          }).toString(),
      phone: json['phone_number']?.toString(),
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
    );
  }

  final String brand;
  final String name;
  final String address;
  final String precision;
  final String sourceUrl;
  final String mapUrl;
  final String? phone;
  final double? latitude;
  final double? longitude;

  bool get isMappable =>
      latitude != null &&
      longitude != null &&
      (precision == 'street' || precision == 'area');

  String get area {
    final match = RegExp(
      r'(Quận\s+\d+|Quận\s+(?:Bình Thạnh|Gò Vấp|Tân Bình|Tân Phú)|Huyện\s+Bình Chánh|Thành phố Thủ Đức)',
      caseSensitive: false,
    ).firstMatch(address);
    return match?.group(0) ?? 'Khu vực khác';
  }

  String get precisionLabel => switch (precision) {
    'street' => 'Tọa độ tuyến đường · ước tính',
    'area' => 'Tọa độ khu vực · ước tính',
    'city' => 'Tọa độ thành phố · ước tính',
    _ => 'Chưa có tọa độ',
  };
}

class ServiceCentersPage extends StatefulWidget {
  const ServiceCentersPage({required this.apiClient, super.key});

  final ApiClient apiClient;

  @override
  State<ServiceCentersPage> createState() => _ServiceCentersPageState();
}

class _MapFilterSelection {
  const _MapFilterSelection(this.brand, this.area, this.mappedOnly);

  final String brand;
  final String area;
  final bool mappedOnly;
}

class _ServiceCentersPageState extends State<ServiceCentersPage> {
  final MapController _mapController = MapController();
  final TextEditingController _searchController = TextEditingController();
  List<ServiceCenter> _centers = [];
  bool _loading = true;
  bool _showList = false;
  String _query = '';
  String _brandFilter = 'Tất cả';
  String _areaFilter = 'Tất cả khu vực';
  bool _mappedOnly = false;
  String? _loadError;

  List<ServiceCenter> get _filteredCenters {
    final query = _query.trim().toLowerCase();
    return _centers.where((center) {
      final matchesBrand =
          _brandFilter == 'Tất cả' || center.brand == _brandFilter;
      final matchesArea =
          _areaFilter == 'Tất cả khu vực' || center.area == _areaFilter;
      final matchesMapped = !_mappedOnly || center.isMappable;
      final matchesQuery =
          query.isEmpty ||
          center.brand.toLowerCase().contains(query) ||
          center.name.toLowerCase().contains(query) ||
          center.address.toLowerCase().contains(query);
      return matchesBrand && matchesArea && matchesMapped && matchesQuery;
    }).toList();
  }

  @override
  void initState() {
    super.initState();
    _loadCenters();
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  Future<void> _loadCenters() async {
    try {
      final data = await widget.apiClient.get(
        '/stores/active?city=${Uri.encodeQueryComponent('Hồ Chí Minh')}',
      );
      final centers = (data as List<dynamic>)
          .map(
            (row) =>
                ServiceCenter.fromJson(Map<String, dynamic>.from(row as Map)),
          )
          .toList();
      if (mounted) {
        setState(() {
          _centers = centers;
          _loadError = null;
          _loading = false;
        });
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _loadError = 'Không tải được danh bạ trung tâm: $error';
          _loading = false;
        });
      }
    }
  }

  Future<void> _openUrl(String url, String errorMessage) async {
    final uri = Uri.tryParse(url);
    if (uri == null || uri.scheme != 'https') {
      _showMessage('Đường dẫn nguồn không hợp lệ.');
      return;
    }
    final opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!opened && mounted) _showMessage(errorMessage);
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> _showFilters() async {
    var brand = _brandFilter;
    var area = _areaFilter;
    var mappedOnly = _mappedOnly;
    final brands = _centers.map((center) => center.brand).toSet().toList()
      ..sort();
    final areas = _centers.map((center) => center.area).toSet().toList()
      ..sort();
    final selection = await showModalBottomSheet<_MapFilterSelection>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      builder: (context) => StatefulBuilder(
        builder: (context, setSheetState) => SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  'Lọc trung tâm',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: brand,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'Hãng xe'),
                  items: [
                    const DropdownMenuItem(
                      value: 'Tất cả',
                      child: Text('Tất cả hãng'),
                    ),
                    for (final item in brands)
                      DropdownMenuItem(value: item, child: Text(item)),
                  ],
                  onChanged: (value) {
                    if (value != null) setSheetState(() => brand = value);
                  },
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: area,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'Khu vực'),
                  items: [
                    const DropdownMenuItem(
                      value: 'Tất cả khu vực',
                      child: Text('Tất cả khu vực TP. Hồ Chí Minh'),
                    ),
                    for (final item in areas)
                      DropdownMenuItem(value: item, child: Text(item)),
                  ],
                  onChanged: (value) {
                    if (value != null) setSheetState(() => area = value);
                  },
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('Chỉ hiện điểm có ghim trên bản đồ'),
                  value: mappedOnly,
                  onChanged: (value) => setSheetState(() => mappedOnly = value),
                ),
                FilledButton(
                  onPressed: () => Navigator.pop(
                    context,
                    _MapFilterSelection(brand, area, mappedOnly),
                  ),
                  child: const Text('Áp dụng bộ lọc'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
    if (selection == null || !mounted) return;
    setState(() {
      _brandFilter = selection.brand;
      _areaFilter = selection.area;
      _mappedOnly = selection.mappedOnly;
    });
  }

  void _selectCenter(ServiceCenter center) {
    if (!center.isMappable) {
      _openUrl(center.mapUrl, 'Không mở được Google Maps.');
      return;
    }

    _mapController.move(LatLng(center.latitude!, center.longitude!), 15);
    setState(() => _showList = false);
    _showCenterDetails(center);
  }

  Future<void> _callCenter(String phone) async {
    final uri = Uri(scheme: 'tel', path: phone);
    final opened = await launchUrl(uri);
    if (!opened && mounted) _showMessage('Không gọi được số điện thoại này.');
  }

  void _showCenterDetails(ServiceCenter center) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (context) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(center.name, style: Theme.of(context).textTheme.titleLarge),
              const SizedBox(height: 8),
              Text('Hãng: ${center.brand}'),
              Text(center.address.isEmpty ? 'Chưa có địa chỉ' : center.address),
              if (center.phone != null) Text('Điện thoại: ${center.phone}'),
              const SizedBox(height: 8),
              Text(center.precisionLabel),
              const SizedBox(height: 12),
              if (center.phone != null)
                FilledButton.icon(
                  onPressed: () => _callCenter(center.phone!),
                  icon: const Icon(Icons.call_outlined),
                  label: const Text('Gọi trung tâm để xác nhận dịch vụ'),
                ),
              FilledButton.icon(
                onPressed: () =>
                    _openUrl(center.mapUrl, 'Không mở được Google Maps.'),
                icon: const Icon(Icons.directions_outlined),
                label: const Text('Tìm địa chỉ trên Google Maps'),
              ),
              if (center.sourceUrl.isNotEmpty)
                TextButton(
                  onPressed: () =>
                      _openUrl(center.sourceUrl, 'Không mở được danh bạ hãng.'),
                  child: const Text('Nguồn danh bạ chính hãng'),
                ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (_loadError case final error?) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(error, textAlign: TextAlign.center),
              const SizedBox(height: 12),
              FilledButton(
                onPressed: _loadCenters,
                child: const Text('Thử lại'),
              ),
            ],
          ),
        ),
      );
    }

    final centers = _filteredCenters;
    final mappedCenters = centers.where((center) => center.isMappable);

    return Stack(
      children: [
        FlutterMap(
          mapController: _mapController,
          options: const MapOptions(
            initialCenter: LatLng(10.8231, 106.6297),
            initialZoom: 10,
            minZoom: 4,
            maxZoom: 18,
          ),
          children: [
            TileLayer(
              urlTemplate:
                  'https://a.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png',
              userAgentPackageName: 'com.example.frontend',
              maxZoom: 19,
              keepBuffer: 3,
            ),
            MarkerLayer(
              markers: [
                for (final center in mappedCenters)
                  Marker(
                    point: LatLng(center.latitude!, center.longitude!),
                    width: 44,
                    height: 48,
                    child: GestureDetector(
                      onTap: () => _showCenterDetails(center),
                      child: const Icon(
                        Icons.location_pin,
                        color: Color(0xfff16523),
                        size: 42,
                      ),
                    ),
                  ),
              ],
            ),
            RichAttributionWidget(
              attributions: [
                TextSourceAttribution(
                  '© OpenStreetMap contributors · HOT',
                  onTap: () => _openUrl(
                    'https://www.openstreetmap.org/copyright',
                    'Không mở được OpenStreetMap.',
                  ),
                ),
              ],
            ),
          ],
        ),
        Positioned(
          top: 12,
          left: 12,
          right: 12,
          child: Column(
            children: [
              Material(
                elevation: 3,
                borderRadius: BorderRadius.circular(14),
                child: TextField(
                  controller: _searchController,
                  onChanged: (value) => setState(() => _query = value),
                  decoration: InputDecoration(
                    hintText: 'Tìm hãng, trung tâm, đường hoặc khu vực',
                    prefixIcon: const Icon(Icons.search),
                    suffixIcon: _query.isEmpty
                        ? null
                        : IconButton(
                            onPressed: () {
                              _searchController.clear();
                              setState(() => _query = '');
                            },
                            icon: const Icon(Icons.clear),
                          ),
                    filled: true,
                    fillColor: Theme.of(context).colorScheme.surface,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(14),
                      borderSide: BorderSide.none,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Chip(
                    avatar: const Icon(Icons.storefront_outlined, size: 18),
                    label: Text(
                      '${centers.length} điểm · ${mappedCenters.length} ghim',
                    ),
                    backgroundColor: Theme.of(context).colorScheme.surface,
                  ),
                  const Spacer(),
                  IconButton.filledTonal(
                    tooltip: 'Lọc theo hãng và khu vực',
                    onPressed: _showFilters,
                    icon: Icon(
                      _brandFilter != 'Tất cả' ||
                              _areaFilter != 'Tất cả khu vực' ||
                              _mappedOnly
                          ? Icons.filter_alt
                          : Icons.filter_alt_outlined,
                    ),
                  ),
                  IconButton.filledTonal(
                    tooltip: _showList ? 'Xem bản đồ' : 'Xem danh sách',
                    onPressed: () => setState(() => _showList = !_showList),
                    icon: Icon(_showList ? Icons.map_outlined : Icons.list_alt),
                  ),
                ],
              ),
            ],
          ),
        ),
        if (_showList)
          Positioned.fill(
            top: 132,
            child: Material(
              color: Theme.of(context).colorScheme.surface,
              child: centers.isEmpty
                  ? const Center(child: Text('Không tìm thấy trung tâm.'))
                  : ListView.separated(
                      padding: const EdgeInsets.fromLTRB(12, 8, 12, 24),
                      itemCount: centers.length,
                      separatorBuilder: (_, _) => const SizedBox(height: 4),
                      itemBuilder: (context, index) {
                        final center = centers[index];
                        return Card(
                          child: ListTile(
                            leading: const Icon(
                              Icons.location_pin,
                              color: Color(0xfff16523),
                            ),
                            title: Text('${center.brand} · ${center.name}'),
                            subtitle: Text(
                              '${center.address.isEmpty ? 'Chưa có địa chỉ' : center.address}\n'
                              '${center.precisionLabel}'
                              '${center.phone == null ? '' : '\n${center.phone}'}',
                            ),
                            isThreeLine: true,
                            onTap: () => _selectCenter(center),
                            trailing: const Icon(Icons.chevron_right),
                          ),
                        );
                      },
                    ),
            ),
          ),
        if (centers.isNotEmpty && mappedCenters.isEmpty && !_showList)
          Positioned(
            bottom: 20,
            left: 16,
            right: 16,
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Text(
                  'Một số điểm chỉ có địa chỉ từ danh bạ hãng, chưa có tọa độ ghim chính xác. Chọn danh sách để mở địa chỉ trên Google Maps.',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ),
            ),
          ),
      ],
    );
  }
}
