import 'package:flutter/material.dart';
import 'package:frontend/core/data/api_client.dart';

class SupportRequestsAdminPage extends StatefulWidget {
  const SupportRequestsAdminPage({required this.apiClient, super.key});

  final ApiClient apiClient;

  @override
  State<SupportRequestsAdminPage> createState() =>
      _SupportRequestsAdminPageState();
}

class _SupportRequestsAdminPageState extends State<SupportRequestsAdminPage> {
  List<dynamic> requests = [];
  bool loading = true;
  String? loadError;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final result = await widget.apiClient.get('/support-requests');
      requests = List<dynamic>.from(result);
      loadError = null;
    } catch (error) {
      loadError = error.toString();
    }
    if (mounted) setState(() => loading = false);
  }

  Future<void> _reply(dynamic request) async {
    final details = await showDialog<_ReplyDetails>(
      context: context,
      builder: (context) => const _ReplyDialog(),
    );
    if (details == null) return;
    try {
      await widget.apiClient.request(
        'PATCH',
        '/support-requests/${request['id']}',
        body: {'status': details.status, 'response': details.response},
      );
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('Đã gửi phản hồi.')));
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Không gửi được: $error')));
      }
    }
  }

  Future<void> _delete(dynamic request) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Xóa yêu cầu hỗ trợ?'),
        content: const Text('Thao tác này không thể hoàn tác.'),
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
        '/support-requests/${request['id']}',
      );
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('Đã xóa yêu cầu.')));
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Không xóa được yêu cầu: $error')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Yêu cầu hỗ trợ')),
    body: RefreshIndicator(
      onRefresh: _load,
      child: loading
          ? const Center(child: CircularProgressIndicator())
          : loadError != null
          ? ListView(
              children: [
                Padding(
                  padding: const EdgeInsets.all(24),
                  child: Text('Không tải được yêu cầu: $loadError'),
                ),
              ],
            )
          : requests.isEmpty
          ? ListView(
              children: const [
                Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: Text('Chưa có yêu cầu hỗ trợ.')),
                ),
              ],
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                for (final request in requests)
                  Card(
                    child: ExpansionTile(
                      title: Text(request['subject'] ?? 'Yêu cầu hỗ trợ'),
                      subtitle: Text(
                        '${request['status']} · Khách hàng ${request['owner_id']}',
                      ),
                      childrenPadding: const EdgeInsets.all(16),
                      children: [
                        Align(
                          alignment: Alignment.centerLeft,
                          child: Text(request['message'] ?? ''),
                        ),
                        if ((request['response'] as String?)?.isNotEmpty ==
                            true)
                          Padding(
                            padding: const EdgeInsets.only(top: 8),
                            child: Align(
                              alignment: Alignment.centerLeft,
                              child: Text('Phản hồi: ${request['response']}'),
                            ),
                          ),
                        Align(
                          alignment: Alignment.centerRight,
                          child: Wrap(
                            spacing: 8,
                            children: [
                              TextButton.icon(
                                onPressed: () => _reply(request),
                                icon: const Icon(Icons.reply),
                                label: Text(
                                  request['status'] == 'RESOLVED'
                                      ? 'Cập nhật phản hồi'
                                      : 'Phản hồi',
                                ),
                              ),
                              TextButton.icon(
                                onPressed: () => _delete(request),
                                icon: const Icon(Icons.delete_outline),
                                label: const Text('Xóa'),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
    ),
  );
}

class _ReplyDetails {
  const _ReplyDetails({required this.status, required this.response});

  final String status;
  final String response;
}

class _ReplyDialog extends StatefulWidget {
  const _ReplyDialog();

  @override
  State<_ReplyDialog> createState() => _ReplyDialogState();
}

class _ReplyDialogState extends State<_ReplyDialog> {
  final _response = TextEditingController();
  String _status = 'IN_PROGRESS';

  @override
  void dispose() {
    _response.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Phản hồi khách hàng'),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        DropdownButtonFormField<String>(
          initialValue: _status,
          decoration: const InputDecoration(labelText: 'Trạng thái'),
          items: const [
            DropdownMenuItem(value: 'IN_PROGRESS', child: Text('Đang xử lý')),
            DropdownMenuItem(value: 'RESOLVED', child: Text('Đã giải quyết')),
          ],
          onChanged: (value) {
            if (value != null) setState(() => _status = value);
          },
        ),
        const SizedBox(height: 12),
        TextField(
          controller: _response,
          minLines: 3,
          maxLines: 6,
          maxLength: 4000,
          onChanged: (_) => setState(() {}),
          decoration: const InputDecoration(labelText: 'Nội dung phản hồi'),
        ),
      ],
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Hủy'),
      ),
      FilledButton(
        onPressed: _response.text.trim().length < 2
            ? null
            : () => Navigator.pop(
                context,
                _ReplyDetails(status: _status, response: _response.text.trim()),
              ),
        child: const Text('Gửi'),
      ),
    ],
  );
}
