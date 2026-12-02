import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';
import 'package:frontend/core/localization/app_localizations.dart';

class SupportPage extends StatefulWidget {
  const SupportPage({required this.userId, required this.apiClient, super.key});

  final String userId;
  final ApiClient apiClient;

  @override
  State<SupportPage> createState() => _SupportPageState();
}

class _SupportPageState extends State<SupportPage> {
  List<dynamic> requests = [];
  bool loading = true;
  bool submitting = false;
  String? loadError;

  @override
  void initState() {
    super.initState();
    _loadRequests();
  }

  Future<void> _loadRequests() async {
    try {
      final result = await widget.apiClient.get(
        '/support-requests/user/${widget.userId}',
      );
      requests = List<dynamic>.from(result);
      loadError = null;
    } catch (error) {
      loadError = localizedError(error, AppLocalizations.of(context));
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> _createRequest() async {
    final details = await showDialog<_SupportDetails>(
      context: context,
      builder: (context) => const _SupportRequestDialog(),
    );
    if (details == null) return;

    setState(() => submitting = true);
    try {
      await widget.apiClient.post('/support-requests', {
        'owner_id': widget.userId,
        'subject': details.subject,
        'message': details.message,
      });
      await _loadRequests();
      _showMessage(AppLocalizations.of(context).text('supportSent'));
    } catch (error) {
      _showMessage(AppLocalizations.of(context).text('supportSendFailed'));
    } finally {
      if (mounted) setState(() => submitting = false);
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
    return Scaffold(
      appBar: AppBar(title: Text(strings.text('supportTitle'))),
      body: RefreshIndicator(
        onRefresh: _loadRequests,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
          children: [
            Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 720),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Card(
                      color: theme.colorScheme.primaryContainer,
                      child: Padding(
                        padding: const EdgeInsets.all(20),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            CircleAvatar(
                              radius: 25,
                              backgroundColor: theme.colorScheme.surface,
                              child: Icon(
                                Icons.support_agent,
                                color: theme.colorScheme.primary,
                                size: 28,
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    strings.text('supportIntro'),
                                    style: theme.textTheme.titleMedium
                                        ?.copyWith(fontWeight: FontWeight.w700),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(strings.text('supportFaq')),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 20),
                    _FaqTile(
                      title: strings.text('supportFaqBooking'),
                      body: strings.text('supportFaqBookingAnswer'),
                    ),
                    _FaqTile(
                      title: strings.text('supportFaqQuote'),
                      body: strings.text('supportFaqQuoteAnswer'),
                    ),
                    _FaqTile(
                      title: strings.text('supportFaqPayment'),
                      body: strings.text('supportFaqPaymentAnswer'),
                    ),
                    const SizedBox(height: 12),
                    FilledButton.icon(
                      onPressed: submitting ? null : _createRequest,
                      icon: submitting
                          ? const SizedBox(
                              width: 18,
                              height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.edit_note),
                      label: Text(
                        submitting
                            ? strings.text('supportSending')
                            : strings.text('supportCreate'),
                      ),
                    ),
                    const SizedBox(height: 28),
                    Text(
                      strings.text('supportMyRequests'),
                      style: theme.textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 8),
                    if (loading)
                      const Padding(
                        padding: EdgeInsets.all(28),
                        child: Center(child: CircularProgressIndicator()),
                      )
                    else if (loadError != null)
                      _SupportEmptyState(
                        icon: Icons.cloud_off_outlined,
                        message:
                            '${strings.text('supportLoadingError')} $loadError',
                        onRetry: _loadRequests,
                      )
                    else if (requests.isEmpty)
                      _SupportEmptyState(
                        icon: Icons.inbox_outlined,
                        message: strings.text('supportEmpty'),
                      )
                    else
                      for (final request in requests)
                        _SupportRequestCard(request: request),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FaqTile extends StatelessWidget {
  const _FaqTile({required this.title, required this.body});

  final String title;
  final String body;

  @override
  Widget build(BuildContext context) => Card(
    margin: const EdgeInsets.only(bottom: 8),
    child: ExpansionTile(
      title: Text(title),
      childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      children: [Align(alignment: Alignment.centerLeft, child: Text(body))],
    ),
  );
}

class _SupportEmptyState extends StatelessWidget {
  const _SupportEmptyState({
    required this.icon,
    required this.message,
    this.onRetry,
  });

  final IconData icon;
  final String message;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        children: [
          Icon(icon, size: 32, color: Theme.of(context).colorScheme.primary),
          const SizedBox(height: 8),
          Text(message, textAlign: TextAlign.center),
          if (onRetry != null) ...[
            const SizedBox(height: 8),
            TextButton(
              onPressed: onRetry,
              child: Text(AppLocalizations.of(context).text('retry')),
            ),
          ],
        ],
      ),
    ),
  );
}

class _SupportRequestCard extends StatelessWidget {
  const _SupportRequestCard({required this.request});

  final dynamic request;

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final status = _statusLabel(
      request['status']?.toString() ?? 'OPEN',
      strings,
    );
    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ExpansionTile(
        leading: const CircleAvatar(child: Icon(Icons.support_agent)),
        title: Text(
          request['subject']?.toString() ?? strings.text('supportRequestTitle'),
        ),
        subtitle: Text('$status · ${_formatDate(request['created_at'])}'),
        childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
        children: [
          Align(
            alignment: Alignment.centerLeft,
            child: Text(request['message']?.toString() ?? ''),
          ),
          if ((request['response'] as String?)?.isNotEmpty == true)
            Align(
              alignment: Alignment.centerLeft,
              child: Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Text(
                  '${strings.text('supportResponse')}: ${request['response']}',
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _SupportDetails {
  const _SupportDetails({required this.subject, required this.message});

  final String subject;
  final String message;
}

class _SupportRequestDialog extends StatefulWidget {
  const _SupportRequestDialog();

  @override
  State<_SupportRequestDialog> createState() => _SupportRequestDialogState();
}

class _SupportRequestDialogState extends State<_SupportRequestDialog> {
  final _formKey = GlobalKey<FormState>();
  final _subject = TextEditingController();
  final _message = TextEditingController();

  @override
  void dispose() {
    _subject.dispose();
    _message.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    Navigator.pop(
      context,
      _SupportDetails(
        subject: _subject.text.trim(),
        message: _message.text.trim(),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    return AlertDialog(
      scrollable: true,
      title: Text(strings.text('supportRequestTitle')),
      content: Form(
        key: _formKey,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
              controller: _subject,
              maxLength: 150,
              textCapitalization: TextCapitalization.sentences,
              decoration: InputDecoration(
                labelText: strings.text('supportSubject'),
              ),
              validator: (value) {
                final length = value?.trim().length ?? 0;
                return length < 3 || length > 150
                    ? strings.text('supportSubjectRequired')
                    : null;
              },
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _message,
              minLines: 3,
              maxLines: 5,
              maxLength: 4000,
              textCapitalization: TextCapitalization.sentences,
              decoration: InputDecoration(
                labelText: strings.text('supportMessage'),
                alignLabelWithHint: true,
              ),
              validator: (value) => (value?.trim().length ?? 0) < 10
                  ? strings.text('supportMessageRequired')
                  : null,
            ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: Text(strings.text('supportCancel')),
        ),
        FilledButton(onPressed: _submit, child: Text(strings.text('send'))),
      ],
    );
  }
}

String _statusLabel(String status, AppLocalizations strings) =>
    switch (status) {
      'OPEN' => strings.text('supportPending'),
      'IN_PROGRESS' => strings.text('supportInProgress'),
      'RESOLVED' => strings.text('supportResolved'),
      _ => status,
    };

String _formatDate(dynamic value) {
  final date = DateTime.tryParse(value?.toString() ?? '');
  if (date == null) return '';
  return '${date.day.toString().padLeft(2, '0')}/${date.month.toString().padLeft(2, '0')}/${date.year}';
}
