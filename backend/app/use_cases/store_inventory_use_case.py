from typing import List
from uuid import UUID

from app.domain.interfaces.i_store_inventory_repository import IStoreInventoryRepository
from app.domain.models.store_inventory import StoreInventory


class StoreInventoryUseCase:
    def __init__(self, inventory_repo: IStoreInventoryRepository):
        self.inventory_repo = inventory_repo

    async def get_inventory_by_store(self, store_id: UUID) -> List[StoreInventory]:
        return await self.inventory_repo.get_all_by_store(store_id)

    async def get_inventory_by_store_and_part(self, store_id: UUID, part_id: UUID) -> StoreInventory | None:
        return await self.inventory_repo.get_by_store_and_part(store_id, part_id)

    async def create_inventory(self, inventory: StoreInventory) -> StoreInventory:
        return await self.inventory_repo.create_store_inventory(inventory)

    async def update_inventory(self, store_id: UUID, part_id: UUID, stock_quantity: int) -> StoreInventory:
        return await self.inventory_repo.update_store_inventory(store_id, part_id, stock_quantity)

    async def consume_part(self, store_id: UUID, part_id: UUID, quantity: int) -> StoreInventory:
        inventory = await self.inventory_repo.get_by_store_and_part(store_id, part_id)
        if not inventory:
            raise ValueError("inventory_not_found")
        if inventory.stock_quantity < quantity:
            raise ValueError("Not_enough_stock")

        updated_quantity = inventory.stock_quantity - quantity
        return await self.inventory_repo.update_store_inventory(store_id, part_id, updated_quantity)

    async def restock_part(self, store_id: UUID, part_id: UUID, quantity: int) -> StoreInventory:
        inventory = await self.inventory_repo.get_by_store_and_part(store_id, part_id)
        if not inventory:
            raise ValueError("inventory_not_found")
        if quantity < 0:
            raise ValueError("quantity_must_be_positive")
        updated_quantity = inventory.stock_quantity + quantity
        return await self.inventory_repo.update_store_inventory(store_id, part_id, updated_quantity)

    async def delete_inventory(self, inventory_id: UUID) -> None:
        await self.inventory_repo.delete_store_inventory(inventory_id)