from datetime import datetime, timedelta, timezone
import logging
from typing import Awaitable, Callable
from uuid import UUID, uuid4

import jwt
from pwdlib import PasswordHash

from app.repositories.user_repo import UserRepository
from app.models.user import User
from app.schemas.user_schema import LoginRequest, UserCreate
from app.core.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    JWT_ALGORITHM,
    JWT_SECRET,
    MAGIC_LINK_EXPIRE_SECONDS,
    MAGIC_LINK_SECRET,
)

class UserService:
    def __init__(
        self,
        user_repo: UserRepository,
        magic_link_sender: Callable[[str, str, int], Awaitable[None]] | None = None,
    ):
        self.user_repo = user_repo
        self.magic_link_sender = magic_link_sender

    _password_hash = PasswordHash.recommended()
    _logger = logging.getLogger(__name__)

    def _hash_password(self, password: str) -> str:
        return self._password_hash.hash(password)

    @staticmethod
    def _create_magic_link_token(user: User) -> str:
        if not MAGIC_LINK_SECRET:
            raise RuntimeError("magic_link_secret_not_configured")
        expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=MAGIC_LINK_EXPIRE_SECONDS
        )
        return jwt.encode(
            {
                "sub": str(user.id),
                "purpose": "email_verification",
                "exp": expires_at,
            },
            MAGIC_LINK_SECRET,
            algorithm=JWT_ALGORITHM,
        )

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
            raise ValueError("email_required_for_magic_link")
        if self.magic_link_sender:
            token = self._create_magic_link_token(user)
            await self.magic_link_sender(
                user.email,
                token,
                MAGIC_LINK_EXPIRE_SECONDS,
            )
        created = await self.user_repo.create_user(user)
        return created

    async def create_admin_user(self, data: UserCreate) -> User:
        email = str(data.email).lower()
        existing_user = await self.user_repo.get_user_by_email(email)
        if not existing_user and data.phone_number:
            existing_user = await self.user_repo.get_user_by_phone_number(
                data.phone_number
            )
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
            email=email,
            is_verified=True,
        )
        return await self.user_repo.create_user(user)

    async def verify_magic_link(self, token: str) -> User:
        if not MAGIC_LINK_SECRET:
            raise RuntimeError("magic_link_secret_not_configured")
        try:
            claims = jwt.decode(
                token,
                MAGIC_LINK_SECRET,
                algorithms=[JWT_ALGORITHM],
                options={"require": ["exp", "sub", "purpose"]},
            )
        except jwt.InvalidTokenError as error:
            raise ValueError("invalid_or_expired_magic_link") from error

        if claims.get("purpose") != "email_verification":
            raise ValueError("invalid_or_expired_magic_link")
        subject = claims.get("sub")
        if not isinstance(subject, str):
            raise ValueError("invalid_or_expired_magic_link")
        try:
            user_id = UUID(subject)
        except ValueError as error:
            raise ValueError("invalid_or_expired_magic_link") from error
        user = await self.user_repo.get_user_by_id(user_id)
        if not user or user.is_verified:
            raise ValueError("invalid_or_expired_magic_link")
        user.is_verified = True
        return await self.user_repo.update_user(user)

    async def resend_magic_link(self, email: str) -> None:
        user = await self.user_repo.get_user_by_email(email.lower())
        if not user or user.is_verified:
            return
        if not self.magic_link_sender:
            raise RuntimeError("magic_link_sender_not_configured")
        token = self._create_magic_link_token(user)
        await self.magic_link_sender(
            user.email,
            token,
            MAGIC_LINK_EXPIRE_SECONDS,
        )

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