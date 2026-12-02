import re
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.user_role import UserRole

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
        if value is not None and not re.fullmatch(r"\+?\d{8,15}", value):
            raise ValueError("phone_number_must_contain_digits")
        return value

    @model_validator(mode="after")
    def validate_contact(self):
        if not self.email:
            raise ValueError("email_required_for_magic_link")
        return self


class UserAssignmentUpdate(BaseModel):
    role: UserRole
    store_id: Optional[UUID] = None


class UserAdminUpdate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: Optional[str] = Field(default=None, min_length=8, max_length=15)
    role: UserRole
    store_id: Optional[UUID] = None

    @field_validator("phone_number")
    @classmethod
    def validate_admin_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not re.fullmatch(r"\+?\d{8,15}", value):
            raise ValueError("phone_number_must_contain_digits")
        return value

    @model_validator(mode="after")
    def validate_store_assignment(self):
        if self.role in {UserRole.STAFF, UserRole.STORE_MANAGER} and not self.store_id:
            raise ValueError("store_required_for_staff_role")
        if self.role not in {UserRole.STAFF, UserRole.STORE_MANAGER}:
            self.store_id = None
        return self


class UserProfileUpdate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    phone_number: Optional[str] = Field(default=None, min_length=8, max_length=15)

    @field_validator("full_name")
    @classmethod
    def full_name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("full_name_too_short")
        return value

    @field_validator("phone_number")
    @classmethod
    def validate_profile_phone(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            value = value.strip()
            if value and not re.fullmatch(r"\+?\d{8,15}", value):
                raise ValueError("phone_number_must_contain_digits")
            if not value:
                return None
        return value


class PasswordChange(BaseModel):
    current_password: str = Field(..., min_length=8, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class MagicLinkVerify(BaseModel):
    token: str = Field(..., min_length=1, max_length=4096)

class MagicLinkResendRequest(BaseModel):
    email: EmailStr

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