import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/core/data/public_image_url.dart';

void main() {
  test('resolves a backend media path against the API host', () {
    expect(
      publicImageUrl(
        'http://127.0.0.1:8000/api/v1',
        '/media/repair-evidence/sample.jpg',
      ),
      'http://127.0.0.1:8000/media/repair-evidence/sample.jpg',
    );
  });

  test('keeps absolute HTTP image URLs', () {
    expect(
      publicImageUrl('http://127.0.0.1:8000/api/v1', 'https://cdn.test/a.jpg'),
      'https://cdn.test/a.jpg',
    );
  });

  test('rejects empty and unsupported image URLs', () {
    expect(publicImageUrl('http://127.0.0.1:8000/api/v1', null), isNull);
    expect(
      publicImageUrl('http://127.0.0.1:8000/api/v1', 'javascript:alert(1)'),
      isNull,
    );
  });
}
