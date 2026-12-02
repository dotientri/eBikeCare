from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class UserModel(SQLModel, table=True):
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    full_name: str = Field(max_length=100)
    email: Optional[str] = Field(default=None, max_length=254, unique=True, index=True)
    phone_number: Optional[str] = Field(default=None, max_length=15, unique=True, index=True)
    password_hash: str = Field(max_length=255)
    role: str = Field(default="user")
    is_active: bool = Field(default=True)
    store_id: Optional[UUID] = Field(default=None, foreign_key="stores.id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_verified: bool = Field(default=False)