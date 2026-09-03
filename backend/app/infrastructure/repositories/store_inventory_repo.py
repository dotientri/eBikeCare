from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_store_inventory_repository import IStoreInventoryRepository
from app.domain.models.store_inventory import StoreInventory
from app.infrastructure.db.models.store_inventory_db import StoreInventoryModel

class StoreInventoryRepository(IStoreInventoryRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_store_and_part(self, store_id: UUID, part_id: UUID) -> Optional[StoreInventory]:
        statement = select(StoreInventoryModel).where(
            StoreInventoryModel.store_id == store_id,
            StoreInventoryModel.part_id == part_id
        )
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        return StoreInventory(**db_obj.model_dump())

    async def get_all_by_store(self, store_id: UUID) -> List[StoreInventory]:
        statement = select(StoreInventoryModel).where(StoreInventoryModel.store_id == store_id)
        result = await self.session.exec(statement)
        return [StoreInventory(**obj.model_dump()) for obj in result.all()]

    async def update_stock(self, store_id: UUID, part_id: UUID, quantity_change: int) -> StoreInventory:
        statement = select(StoreInventoryModel).where(
            StoreInventoryModel.store_id == store_id,
            StoreInventoryModel.part_id == part_id
        )
        result = await self.session.exec(statement)
        db_obj = result.first()
        db_obj.stock_quantity += quantity_change
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return StoreInventory(**db_obj.model_dump())