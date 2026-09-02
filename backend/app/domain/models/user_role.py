

from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    STAFF = "staff"
    STORE_MANAGER = "store_manager"
    USER = "user"