String? publicImageUrl(String baseUrl, dynamic value) {
  final imageUri = Uri.tryParse(value?.toString().trim() ?? '');
  final baseUri = Uri.tryParse(baseUrl);
  if (imageUri == null || imageUri.path.isEmpty || baseUri == null) {
    return null;
  }
  if (imageUri.hasScheme) {
    if (imageUri.scheme != 'http' && imageUri.scheme != 'https') return null;
    return imageUri.toString();
  }
  return baseUri
      .replace(
        path: imageUri.path,
        query: imageUri.hasQuery ? imageUri.query : null,
        fragment: imageUri.hasFragment ? imageUri.fragment : null,
      )
      .toString();
}
