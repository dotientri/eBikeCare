class UserModel {
  const UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    this.isVerified = false,
    this.phone,
    this.role,
    this.storeId,
  });

  final String? role;
  final String? storeId;

  final String id;
  final String email;
  final String fullName;
  final bool isVerified;
  final String? phone;

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id']?.toString() ?? '',
      email: json['email']?.toString() ?? '',
      fullName: json['full_name']?.toString() ?? json['name']?.toString() ?? '',
      isVerified: json['is_verified'] == true,
      phone: (json['phone'] ?? json['phone_number'])?.toString(),
      role: json['role']?.toString(),
      storeId: json['store_id']?.toString(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'email': email,
    'full_name': fullName,
    'is_verified': isVerified,
    'phone': phone,
    'role': role,
    'store_id': storeId,
  };
}
