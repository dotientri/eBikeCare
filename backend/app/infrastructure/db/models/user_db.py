from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

class UserModel(SQLModel, table=True):
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    full_name: str = Field(max_length=100)
    phone_number: str = Field(max_length=15, unique=True)
    password_hash: str = Field(max_length=255)
    role: str = Field(default="CUSTOMER")
    is_active: bool = Field(default=True)
    store_id: Optional[UUID] = Field(default=None, foreign_key="stores.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)