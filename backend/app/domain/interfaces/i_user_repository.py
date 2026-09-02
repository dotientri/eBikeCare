

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from backend.app.domain.models import user_role
from backend.app.domain.models.user import User


class IUserRepository(ABC):
    @abstractmethod
    async def get_all_users(self) -> List[User]:
        pass
    @abstractmethod
    async def get_users_by_name(self, first_name: str, last_name: str) -> List[User]:
        pass
    @abstractmethod
    async def get_user_by_id(self, user_id: UUID) -> Optional[User]:
        pass
    @abstractmethod
    async def get_user_by_email(self, email: str) -> Optional[User]:
        pass
    @abstractmethod
    async def get_user_by_phone_number(self, phone_number: str) -> Optional[User]:
        pass
    @abstractmethod
    async def get_all_users_by_store(self,store_id: UUID) -> List[User]:
        pass
    @abstractmethod
    async def create_user(self, user: User) -> User:
        pass
    @abstractmethod
    async def update_user(self, user: User) -> User:
        pass
    @abstractmethod
    async def update_role(self, user_id: UUID, new_role: user_role) -> User:
        pass
    @abstractmethod
    async def delete_user(self, user_id: UUID) -> None:
        pass
    
   