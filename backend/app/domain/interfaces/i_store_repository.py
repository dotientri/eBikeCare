from abc import ABC, abstractmethod
from app.domain.models.store import Store
from typing import List, Optional
from uuid import UUID

from app.domain.models.store_status import StoreStatus


class IStoreRepository(ABC):
    @abstractmethod
    async def get_store_by_id(self, store_id: UUID) -> Optional[Store]:
        pass
    @abstractmethod
    async def get_store_by_name(self, store_name: str) -> Optional[Store]:
        pass
    @abstractmethod
    async def create_store(self, store: Store) -> Store:
        pass
    @abstractmethod
    async def update_store(self, store: Store) -> Store:
        pass
    @abstractmethod
    async def delete_store(self, store_id: UUID) -> None:
        pass
    @abstractmethod
    async def get_all_stores(self) -> List[Store]:
        pass
    @abstractmethod
    async def get_stores_by_status(self, store_status: StoreStatus) -> List[Store]:
        pass