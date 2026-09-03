from app.domain.models.user import User
from app.domain.interfaces.i_user_repository import IUserRepository
from app.presentation.schemas.user_schema import UserCreate
from uuid import uuid4
from datetime import datetime
import hashlib

class UserUseCase:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    async def register_user(self, data: UserCreate) -> User:
        existing_user = await self.user_repo.get_by_phone(data.phone_number)
        if existing_user:
            raise ValueError("Phone_number_already_exists")

        user = User(
            id=uuid4(),
            full_name=data.full_name,
            phone_number=data.phone_number,
            password_hash=self._hash_password(data.password),
            role=data.role,
            is_active=True,
            store_id=data.store_id,
            created_at=datetime.utcnow()
        )
        return await self.user_repo.create(user)