from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.domain.models.user_role import UserRole


@dataclass
class User:
    id: UUID
    full_name: str
    password_hash: str
    role: UserRole
    is_active: bool
    created_at: datetime
    email: Optional[str] = None
    phone_number: Optional[str] = None
    store_id: Optional[UUID] = None
    is_verified: bool = False
