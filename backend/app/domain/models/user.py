from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from backend.app.domain.models import user_role


@dataclass
class User:
    user_id: UUID
    email: str
    phone_number: str
    first_name: str
    last_name: str
    password: str
    role: user_role
    created_at: datetime
