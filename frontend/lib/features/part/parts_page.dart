import 'package:flutter/material.dart';
import 'package:frontend/core/localization/app_localizations.dart';
import 'package:frontend/features/part/part_repository.dart';
import 'package:url_launcher/url_launcher.dart';

class PartsPage extends StatefulWidget {
  const PartsPage({
    required this.repository,
    required this.canReview,
    super.key,
  });

  final PartRepository repository;
  final bool canReview;

  @override
  State<PartsPage> createState() => _PartsPageState();
}

class _PartsPageState extends State<PartsPage> {
  List<dynamic> parts = [];
  bool loading = true;
  String? loadError;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      parts = await widget.repository.fetchAll();
      loadError = null;
    } catch (error) {
      parts = const <dynamic>[];
      loadError = localizedError(error, AppLocalizations.of(context));
    }

    if (mounted) setState(() => loading = false);
  }

  Future<void> _openSource(String source) async {
    final uri = Uri.tryParse(source);
    const officialHosts = {
      'dat.bike',
      'vinfastauto.com',
      'www.vinfastauto.com',
      'yadea.com.vn',
      'www.yadea.com.vn',
    };
    if (uri == null ||
        uri.scheme != 'https' ||
        !officialHosts.contains(uri.host)) {
      _showMessage('Đường dẫn nguồn hãng xe không hợp lệ.');
      return;
    }

    final opened = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!opened && mounted) {
      _showMessage('Không mở được trang hãng xe.');
    }
  }

  void _showMessage(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> _showPartDetails(Map<String, dynamic> part) =>
      showModalBottomSheet<void>(
        context: context,
        isScrollControlled: true,
        useSafeArea: true,
        showDragHandle: true,
        builder: (context) => _PartDetailSheet(
          part: part,
          repository: widget.repository,
          canReview: widget.canReview,
          onOpenSource: _openSource,
        ),
      );

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    if (loading) {
      return const Center(child: CircularProgressIndicator());
    }

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(
            strings.text('parts'),
            style: Theme.of(context).textTheme.headlineSmall
                ?.copyWith(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 4),
          Text(strings.text('partStockServiceNote')),
          const SizedBox(height: 16),
          if (loadError != null)
            _EmptyState(
              icon: Icons.error_outline,
              text: '${strings.text('partLoadFailed')} $loadError',
              action: TextButton(
                onPressed: _load,
                child: Text(strings.text('retry')),
              ),
            )
          else if (parts.isEmpty)
            const _EmptyState(
              icon: Icons.build,
              text: 'Danh mục hiện chưa có phụ tùng.',
            ),
          ...parts.map((item) {
            final part = Map<String, dynamic>.from(item as Map);
            final name = part['part_name']?.toString() ?? '';
            final brand = part['brand']?.toString() ?? 'Hãng khác';
            return Card(
              margin: const EdgeInsets.only(bottom: 10),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () => _showPartDetails(part),
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Row(
                    children: [
                      Hero(
                        tag: 'part-image-${part['id']}',
                        child: _partImage(
                          part['image_url'],
                          width: 76,
                          height: 76,
                        ),
                      ),
                      const SizedBox(width: 14),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              brand.toUpperCase(),
                              style: Theme.of(context).textTheme.labelSmall
                                  ?.copyWith(
                                    color: Theme.of(context)
                                        .colorScheme
                                        .primary,
                                    fontWeight: FontWeight.bold,
                                    letterSpacing: .7,
                                  ),
                            ),
                            const SizedBox(height: 4),
                            Text(
                              name,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.titleMedium
                                  ?.copyWith(fontWeight: FontWeight.w700),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              _formatPrice(part['base_price']),
                              style: Theme.of(context).textTheme.titleSmall
                                  ?.copyWith(fontWeight: FontWeight.bold),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(width: 4),
                      const Icon(Icons.chevron_right),
                    ],
                  ),
                ),
              ),
            );
          }),
          if (parts.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 8, bottom: 12),
              child: Text(
                strings.text('partStockServiceNote'),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
        ],
      ),
    );
  }
}

class _PartDetailSheet extends StatefulWidget {
  const _PartDetailSheet({
    required this.part,
    required this.repository,
    required this.canReview,
    required this.onOpenSource,
  });

  final Map<String, dynamic> part;
  final PartRepository repository;
  final bool canReview;
  final Future<void> Function(String source) onOpenSource;

  @override
  State<_PartDetailSheet> createState() => _PartDetailSheetState();
}

class _PartDetailSheetState extends State<_PartDetailSheet> {
  final _formKey = GlobalKey<FormState>();
  final _commentController = TextEditingController();
  Map<String, dynamic>? _reviewData;
  bool _loadingReviews = true;
  bool _saving = false;
  int _rating = 0;
  String? _reviewError;

  @override
  void initState() {
    super.initState();
    _loadReviews();
  }

  @override
  void dispose() {
    _commentController.dispose();
    super.dispose();
  }

  Future<void> _loadReviews() async {
    try {
      final result = await widget.repository.fetchReviews(
        widget.part['id'].toString(),
      );
      if (!mounted) return;
      _reviewData = result;
      _rating = (result['my_rating'] as num?)?.toInt() ?? 0;
      _commentController.text = result['my_comment']?.toString() ?? '';
      _reviewError = null;
    } catch (error) {
      if (!mounted) return;
      _reviewError = localizedError(error, AppLocalizations.of(context));
    }
    if (mounted) setState(() => _loadingReviews = false);
  }

  Future<void> _saveReview() async {
    if (!_formKey.currentState!.validate()) return;
    final strings = AppLocalizations.of(context);
    if (_rating == 0) {
      _showMessage(strings.text('partRatingRequired'));
      return;
    }

    setState(() => _saving = true);
    try {
      _reviewData = await widget.repository.saveReview(
        partId: widget.part['id'].toString(),
        rating: _rating,
        comment: _commentController.text,
      );
      _reviewError = null;
      _showMessage(strings.text('partReviewSaved'));
    } catch (error) {
      _showMessage(
        error.toString().contains('customer_role_required')
            ? strings.text('reviewNotAllowed')
            : strings.text('partReviewFailed'),
      );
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
    final theme = Theme.of(context);
    final part = widget.part;
    final reviews = List<dynamic>.from(_reviewData?['reviews'] ?? const []);
    final average = (_reviewData?['average_rating'] as num?)?.toDouble() ?? 0;
    final count = (_reviewData?['review_count'] as num?)?.toInt() ?? 0;
    final source = part['source_url']?.toString();
    final price = part['base_price'];
    final isEstimate = part['price_is_estimate'] == true;

    return FractionallySizedBox(
      heightFactor: .92,
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 720),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 28),
            children: [
              Center(
                child: Hero(
                  tag: 'part-image-${part['id']}',
                  child: _partImage(
                    part['image_url'],
                    width: 220,
                    height: 180,
                    fit: BoxFit.contain,
                  ),
                ),
              ),
              const SizedBox(height: 18),
              Text(
                part['brand']?.toString().toUpperCase() ?? 'EV CARE',
                style: theme.textTheme.labelLarge?.copyWith(
                  color: theme.colorScheme.primary,
                  fontWeight: FontWeight.bold,
                  letterSpacing: 1,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                part['part_name']?.toString() ?? '',
                style: theme.textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 12),
              Card(
                color: theme.colorScheme.surfaceContainerLow,
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        _formatPrice(price),
                        style: theme.textTheme.headlineSmall?.copyWith(
                          fontWeight: FontWeight.bold,
                          color: theme.colorScheme.primary,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        strings.text(
                          isEstimate
                              ? 'partReferencePrice'
                              : 'partPublishedPrice',
                        ),
                      ),
                      if (part['price_checked_at'] != null) ...[
                        const SizedBox(height: 4),
                        Text(
                          '${strings.text('partCheckedOn')}: ${_formatDate(part['price_checked_at'])}',
                          style: theme.textTheme.bodySmall,
                        ),
                      ],
                      if (source != null && source.isNotEmpty) ...[
                        const SizedBox(height: 8),
                        TextButton.icon(
                          onPressed: () => widget.onOpenSource(source),
                          icon: const Icon(Icons.open_in_new),
                          label: Text(strings.text('partSource')),
                        ),
                      ],
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 24),
              Row(
                children: [
                  Expanded(
                    child: Text(
                      strings.text('partReviews'),
                      style: theme.textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  if (!_loadingReviews && count > 0) ...[
                    const Icon(Icons.star, color: Color(0xffe6a51a)),
                    const SizedBox(width: 4),
                    Text(
                      '$average  ·  $count ${strings.text('partReviewCount')}',
                      style: theme.textTheme.titleSmall,
                    ),
                  ],
                ],
              ),
              if (widget.canReview) ...[
                const SizedBox(height: 12),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Form(
                      key: _formKey,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            strings.text('partRating'),
                            style: theme.textTheme.titleSmall,
                          ),
                          const SizedBox(height: 4),
                          Wrap(
                            spacing: 2,
                            children: [
                              for (var star = 1; star <= 5; star++)
                                IconButton(
                                  tooltip: '$star / 5',
                                  onPressed: _saving
                                      ? null
                                      : () => setState(() => _rating = star),
                                  icon: Icon(
                                    star <= _rating
                                        ? Icons.star
                                        : Icons.star_border,
                                    color: const Color(0xffe6a51a),
                                    size: 30,
                                  ),
                                ),
                            ],
                          ),
                          TextFormField(
                            controller: _commentController,
                            minLines: 2,
                            maxLines: 4,
                            maxLength: 1000,
                            textCapitalization: TextCapitalization.sentences,
                            decoration: InputDecoration(
                              labelText: strings.text('partWriteReview'),
                              hintText: strings.text('partReviewHint'),
                              alignLabelWithHint: true,
                            ),
                            validator: (value) =>
                                (value?.trim().length ?? 0) < 10
                                ? strings.text('partReviewRequired')
                                : null,
                          ),
                          const SizedBox(height: 8),
                          SizedBox(
                            width: double.infinity,
                            child: FilledButton.icon(
                              onPressed: _saving ? null : _saveReview,
                              icon: _saving
                                  ? const SizedBox(
                                      width: 18,
                                      height: 18,
                                      child: CircularProgressIndicator(
                                        strokeWidth: 2,
                                      ),
                                    )
                                  : const Icon(Icons.rate_review_outlined),
                              label: Text(strings.text('send')),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ],
              if (_loadingReviews)
                const Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_reviewError != null)
                _EmptyState(
                  icon: Icons.cloud_off_outlined,
                  text: _reviewError!,
                  action: TextButton(
                    onPressed: () {
                      setState(() => _loadingReviews = true);
                      _loadReviews();
                    },
                    child: Text(strings.text('retry')),
                  ),
                )
              else if (reviews.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 20),
                  child: Text(
                    strings.text('partNoReviews'),
                    textAlign: TextAlign.center,
                  ),
                )
              else
                for (final item in reviews)
                  _ReviewCard(review: Map<String, dynamic>.from(item as Map)),
              const SizedBox(height: 16),
              Text(
                strings.text('partStockServiceNote'),
                style: theme.textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ReviewCard extends StatelessWidget {
  const _ReviewCard({required this.review});

  final Map<String, dynamic> review;

  @override
  Widget build(BuildContext context) => Card(
    margin: const EdgeInsets.only(top: 8),
    child: Padding(
      padding: const EdgeInsets.all(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  review['reviewer_name']?.toString() ?? 'Khách hàng',
                  style: const TextStyle(fontWeight: FontWeight.bold),
                ),
              ),
              const Icon(Icons.star, color: Color(0xffe6a51a), size: 18),
              Text('${review['rating'] ?? 0}/5'),
            ],
          ),
          const SizedBox(height: 6),
          Text(review['comment']?.toString() ?? ''),
          const SizedBox(height: 6),
          Text(
            _formatDate(review['created_at']),
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ],
      ),
    ),
  );
}

Widget _partImage(
  dynamic value, {
  required double width,
  required double height,
  BoxFit fit = BoxFit.cover,
}) {
  final imageUrl = value?.toString();
  final uri = imageUrl == null ? null : Uri.tryParse(imageUrl);
  if (uri == null || uri.scheme != 'https' || uri.host.isEmpty) {
    return SizedBox(
      width: width,
      height: height,
      child: const Icon(Icons.build_circle_outlined, size: 40),
    );
  }

  return ClipRRect(
    borderRadius: BorderRadius.circular(12),
    child: Image.network(
      uri.toString(),
      width: width,
      height: height,
      fit: fit,
      cacheWidth: (width * 2).round(),
      cacheHeight: (height * 2).round(),
      frameBuilder: (context, child, frame, wasSynchronouslyLoaded) {
        if (wasSynchronouslyLoaded || frame != null) return child;
        return SizedBox(
          width: width,
          height: height,
          child: const Center(
            child: SizedBox(
              width: 22,
              height: 22,
              child: CircularProgressIndicator(strokeWidth: 2),
            ),
          ),
        );
      },
      errorBuilder: (context, error, stackTrace) => SizedBox(
        width: width,
        height: height,
        child: const Icon(Icons.broken_image_outlined, size: 36),
      ),
    ),
  );
}

String _formatPrice(dynamic value) {
  final amount = (value as num?)?.round();
  if (amount == null) return 'Liên hệ';
  final digits = amount.toString();
  final grouped = digits.replaceAllMapped(
    RegExp(r'\B(?=(\d{3})+(?!\d))'),
    (match) => '.',
  );
  return '$grouped ₫';
}

String _formatDate(dynamic value) {
  final date = DateTime.tryParse(value?.toString() ?? '')?.toLocal();
  if (date == null) return '';
  return '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';
}

class _EmptyState extends StatelessWidget {
  const _EmptyState({required this.icon, required this.text, this.action});

  final IconData icon;
  final String text;
  final Widget? action;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 44),
    child: Column(
      children: [
        Icon(icon, size: 48, color: Colors.grey),
        const SizedBox(height: 12),
        Text(text, textAlign: TextAlign.center),
        ?action,
      ],
    ),
  );
}
