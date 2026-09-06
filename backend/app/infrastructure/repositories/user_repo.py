from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.domain.interfaces.i_user_repository import IUserRepository
from app.domain.models.user import User
from app.domain.models.user_role import UserRole
from app.infrastructure.db.models.user_db import UserModel


class UserRepository(IUserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: UserModel) -> User:
        values = item.model_dump()
        values["role"] = UserRole(values["role"])
        return User(**values)

    async def get_all_users(self) -> List[User]:
        result = await self.session.exec(select(UserModel))
        return [self._to_domain(item) for item in result.all()]

    async def get_users_by_name(self, first_name: str, last_name: str) -> List[User]:
        result = await self.session.exec(select(UserModel).where(UserModel.full_name.contains(f"{first_name} {last_name}")))
        return [self._to_domain(item) for item in result.all()]

    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        return await self._find(UserModel.id == user_id)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        return await self._find(UserModel.email == email.lower())

    async def get_user_by_phone_number(self, phone_number: str) -> Optional[User]:
        return await self._find(UserModel.phone_number == phone_number)

    async def get_all_users_by_store(self, store_id: UUID) -> List[User]:
        result = await self.session.exec(select(UserModel).where(UserModel.store_id == store_id))
        return [self._to_domain(item) for item in result.all()]

    async def _find(self, condition) -> Optional[User]:
        result = await self.session.exec(select(UserModel).where(condition))
        item = result.first()
        return self._to_domain(item) if item else None

    async def create_user(self, user: User) -> User:
        item = UserModel(**user.__dict__)
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_user(self, user: User) -> User:
        item = UserModel(**user.__dict__)
        await self.session.merge(item)
        await self.session.commit()
        return user

    async def update_role(self, user_id: UUID, new_role: UserRole) -> User:
        user = await self.get_user_by_id(user_id)
        if not user:
            raise ValueError("user_not_found")
        user.role = new_role
        return await self.update_user(user)

    async def delete_user(self, user_id: UUID) -> None:
        item = await self.session.get(UserModel, user_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()