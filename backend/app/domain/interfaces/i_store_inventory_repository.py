
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from backend.app.domain.models.store_inventory import StoreInventory


class iStoreInventoryRepository(ABC):
    @abstractmethod
    async def get_by_store_and_part(self, store_id: UUID, part_id: UUID) -> Optional[StoreInventory]:
        pass
    @abstractmethod
    async def get_all_by_store(self,store_id: UUID) -> List[StoreInventory]:
        pass
    @abstractmethod
    async def create_store_inventory(self, store_inventory: StoreInventory) -> StoreInventory:
        pass
    @abstractmethod
    async def update_store_inventory(self, store_id: UUID, part_id: UUID, stock_quantity: int) -> StoreInventory:
        pass
    @abstractmethod
    async def delete_store_inventory(self, inventory_id: UUID) -> None:
        pass
    
    