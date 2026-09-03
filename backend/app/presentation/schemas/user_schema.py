from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.domain.models.user_role import UserRole

class UserCreate(BaseModel):
    full_name: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    password: str = Field(..., min_length=6)
    role: UserRole = Field(default=UserRole.CUSTOMER)
    store_id: Optional[UUID] = None

class UserResponse(BaseModel):
    id: UUID
    full_name: str
    phone_number: str
    role: UserRole
    is_active: bool
    store_id: Optional[UUID]
    created_at: datetime

    class Config:
        from_attributes = True