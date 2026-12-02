enum UserRole {
  user('user'),
  staff('staff'),
  storeManager('store_manager'),
  admin('admin');

  const UserRole(this.value);

  final String value;
}
