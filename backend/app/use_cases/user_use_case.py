from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
import logging
from typing import Awaitable, Callable, Dict, Tuple
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from app.domain.interfaces.i_user_repository import IUserRepository
from app.domain.models.user import User
from app.presentation.schemas.user_schema import LoginRequest, UserCreate
from app.infrastructure.config import ACCESS_TOKEN_EXPIRE_MINUTES, JWT_ALGORITHM, JWT_SECRET, OTP_EXPIRE_SECONDS, OTP_SECRET

class UserUseCase:
    def __init__(
        self,
        user_repo: IUserRepository,
        otp_sender: Callable[[str, str, int], Awaitable[None]] | None = None,
    ):
        self.user_repo = user_repo
        self.otp_sender = otp_sender

    _password_hash = PasswordHash.recommended()
    _otps: Dict[str, Tuple[str, datetime]] = {}
    _logger = logging.getLogger(__name__)

    def _hash_password(self, password: str) -> str:
        return self._password_hash.hash(password)

    @staticmethod
    def _hash_otp(otp: str) -> str:
        if not OTP_SECRET:
            raise RuntimeError("otp_secret_not_configured")
        return hmac.new(OTP_SECRET.encode(), otp.encode(), hashlib.sha256).hexdigest()

    async def get_all_users(self):
        return await self.user_repo.get_all_users()

    async def get_users_by_name(self, first_name: str, last_name: str):
        return await self.user_repo.get_users_by_name(first_name, last_name)

    async def get_user_by_id(self, user_id):
        return await self.user_repo.get_user_by_id(user_id)

    async def get_user_by_email(self, email: str):
        return await self.user_repo.get_user_by_email(email)

    async def get_user_by_phone_number(self, phone_number: str):
        return await self.user_repo.get_user_by_phone_number(phone_number)

    async def get_users_by_store(self, store_id):
        return await self.user_repo.get_all_users_by_store(store_id)

    async def update_user(self, user: User) -> User:
        return await self.user_repo.update_user(user)

    async def update_role(self, user_id, new_role):
        return await self.user_repo.update_role(user_id, new_role)

    async def delete_user(self, user_id) -> None:
        await self.user_repo.delete_user(user_id)

    async def register_user(self, data: UserCreate) -> User:
        existing_user = (await self.user_repo.get_user_by_email(str(data.email)) if data.email else None)
        if not existing_user and data.phone_number:
            existing_user = await self.user_repo.get_user_by_phone_number(data.phone_number)
        if existing_user:
            raise ValueError("email_or_phone_already_exists")

        user = User(
            id=uuid4(),
            full_name=data.full_name,
            phone_number=data.phone_number,
            password_hash=self._hash_password(data.password),
            role=data.role,
            is_active=True,
            store_id=data.store_id,
            created_at=datetime.now(timezone.utc),
            email=str(data.email).lower() if data.email else None,
            is_verified=False,
        )
        if not user.email:
            raise ValueError("email_required_for_otp")
        otp = f"{secrets.randbelow(1000000):06d}"
        if self.otp_sender:
            otp_hash = self._hash_otp(otp)
            await self.otp_sender(user.email, otp, OTP_EXPIRE_SECONDS)
        else:
            otp_hash = otp
        created = await self.user_repo.create_user(user)
        identifier = self._identifier(created)
        self._otps[identifier] = (otp_hash, datetime.now(timezone.utc) + timedelta(seconds=OTP_EXPIRE_SECONDS))
        return created

    @staticmethod
    def _identifier(user: User) -> str:
        return user.email or user.phone_number or str(user.id)

    async def verify_otp(self, identifier: str, otp: str) -> User:
        key = identifier.lower() if "@" in identifier else identifier
        record = self._otps.get(key)
        submitted_otp = self._hash_otp(otp) if self.otp_sender else otp
        if not record or datetime.now(timezone.utc) >= record[1] or not secrets.compare_digest(record[0], submitted_otp):
            raise ValueError("invalid_or_expired_otp")
        user = await self.user_repo.get_user_by_email(key) if "@" in key else await self.user_repo.get_user_by_phone_number(key)
        if not user:
            raise ValueError("user_not_found")
        user.is_verified = True
        self._otps.pop(key, None)
        return await self.user_repo.update_user(user)

    async def login(self, data: LoginRequest) -> str:
        identifier = data.identifier.lower() if "@" in data.identifier else data.identifier
        user = await self.user_repo.get_user_by_email(identifier) if "@" in identifier else await self.user_repo.get_user_by_phone_number(identifier)
        if not user or not self._password_hash.verify(data.password, user.password_hash):
            raise ValueError("invalid_credentials")
        if not user.is_active or not user.is_verified:
            raise ValueError("account_not_verified")
        if not JWT_SECRET:
            raise RuntimeError("jwt_secret_not_configured")
        expires = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        return jwt.encode({"sub": str(user.id), "role": user.role.value, "exp": expires}, JWT_SECRET, algorithm=JWT_ALGORITHM)