from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.domain.models.user_role import UserRole

class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: Optional[str] = Field(default=None, min_length=8, max_length=15)
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole = Field(default=UserRole.USER)
    store_id: Optional[UUID] = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not value.replace("+", "").isdigit():
            raise ValueError("phone_number_must_contain_digits")
        return value

    @model_validator(mode="after")
    def validate_contact(self):
        if not self.email:
            raise ValueError("email_required_for_otp")
        return self

class OTPVerify(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=254)
    otp: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")

class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)

class UserResponse(BaseModel):
    id: UUID
    full_name: str
    phone_number: Optional[str] = None
    email: Optional[str] = None
    role: UserRole
    is_active: bool
    store_id: Optional[UUID]
    created_at: datetime
    is_verified: bool

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"