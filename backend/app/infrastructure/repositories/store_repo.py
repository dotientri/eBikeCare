from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.domain.interfaces.i_store_repository import IStoreRepository
from app.domain.models.store import Store
from app.infrastructure.db.models.store_db import StoreModel


class StoreRepository(IStoreRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: StoreModel) -> Store:
        return Store(**item.model_dump())

    async def get_store_by_id(self, store_id: UUID) -> Optional[Store]:
        item = await self.session.get(StoreModel, store_id)
        return self._to_domain(item) if item else None

    async def get_store_by_name(self, store_name: str) -> Optional[Store]:
        result = await self.session.exec(select(StoreModel).where(StoreModel.store_name == store_name))
        item = result.first()
        return self._to_domain(item) if item else None

    async def get_all_stores(self) -> List[Store]:
        result = await self.session.exec(select(StoreModel))
        return [self._to_domain(item) for item in result.all()]

    async def get_stores_by_status(self, store_status) -> List[Store]:
        result = await self.session.exec(select(StoreModel).where(StoreModel.status == store_status.value))
        return [self._to_domain(item) for item in result.all()]

    async def get_all_active(self) -> List[Store]:
        return await self.get_stores_by_status(type("Status", (), {"value": "OPEN"})())

    async def create_store(self, store: Store) -> Store:
        item = StoreModel(**store.__dict__)
        self.session.add(item)
        await self.session.commit()
        return store

    async def update_store(self, store: Store) -> Store:
        await self.session.merge(StoreModel(**store.__dict__))
        await self.session.commit()
        return store

    async def delete_store(self, store_id: UUID) -> None:
        item = await self.session.get(StoreModel, store_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()