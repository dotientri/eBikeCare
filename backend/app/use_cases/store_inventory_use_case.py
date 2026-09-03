from app.domain.models.store_inventory import StoreInventory
from app.domain.interfaces.i_store_inventory_repository import IStoreInventoryRepository
from uuid import UUID
from typing import List

class StoreInventoryUseCase:
    def __init__(self, inventory_repo: IStoreInventoryRepository):
        self.inventory_repo = inventory_repo

    async def get_inventory_by_store(self, store_id: UUID) -> List[StoreInventory]:
        return await self.inventory_repo.get_all_by_store(store_id)

    async def consume_part(self, store_id: UUID, part_id: UUID, quantity: int) -> StoreInventory:
        inventory = await self.inventory_repo.get_by_store_and_part(store_id, part_id)
        if not inventory or inventory.stock_quantity < quantity:
            raise ValueError("Not_enough_stock")
        
        return await self.inventory_repo.update_stock(store_id, part_id, -quantity)