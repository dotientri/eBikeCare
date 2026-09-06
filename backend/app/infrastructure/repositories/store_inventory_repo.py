from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.domain.interfaces.i_store_inventory_repository import IStoreInventoryRepository
from app.domain.models.store_inventory import StoreInventory
from app.infrastructure.db.models.store_inventory_db import StoreInventoryModel


class StoreInventoryRepository(IStoreInventoryRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: StoreInventoryModel) -> StoreInventory:
        values = item.model_dump()
        values["inventory_id"] = values.pop("id")
        return StoreInventory(**values)

    async def get_by_store_and_part(self, store_id: UUID, part_id: UUID) -> Optional[StoreInventory]:
        result = await self.session.exec(
            select(StoreInventoryModel).where(
                StoreInventoryModel.store_id == store_id,
                StoreInventoryModel.part_id == part_id,
            )
        )
        item = result.first()
        return self._to_domain(item) if item else None

    async def get_all_by_store(self, store_id: UUID) -> List[StoreInventory]:
        result = await self.session.exec(select(StoreInventoryModel).where(StoreInventoryModel.store_id == store_id))
        return [self._to_domain(item) for item in result.all()]

    async def create_store_inventory(self, store_inventory: StoreInventory) -> StoreInventory:
        item = StoreInventoryModel(
            id=store_inventory.inventory_id,
            store_id=store_inventory.store_id,
            part_id=store_inventory.part_id,
            stock_quantity=store_inventory.stock_quantity,
            last_updated=store_inventory.last_updated,
        )
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_store_inventory(self, store_id: UUID, part_id: UUID, stock_quantity: int) -> StoreInventory:
        item = await self.get_by_store_and_part(store_id, part_id)
        if not item:
            raise ValueError("inventory_not_found")
        db_item = await self.session.get(StoreInventoryModel, item.inventory_id)
        db_item.stock_quantity = stock_quantity
        db_item.last_updated = item.last_updated
        await self.session.commit()
        await self.session.refresh(db_item)
        return self._to_domain(db_item)

    async def delete_store_inventory(self, inventory_id: UUID) -> None:
        item = await self.session.get(StoreInventoryModel, inventory_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def update_stock(self, store_id: UUID, part_id: UUID, quantity_change: int) -> StoreInventory:
        inventory = await self.get_by_store_and_part(store_id, part_id)
        if not inventory:
            raise ValueError("inventory_not_found")
        return await self.update_store_inventory(store_id, part_id, inventory.stock_quantity + quantity_change)