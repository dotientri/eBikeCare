from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.store import Store
from app.database.models.store_db import StoreModel


class StoreRepository:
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
        result = await self.session.exec(
            select(StoreModel).where(
                StoreModel.address.ilike("%Hồ Chí Minh%")
            )
        )
        return [self._to_domain(item) for item in result.all()]

    async def get_stores_by_status(self, store_status) -> List[Store]:
        result = await self.session.exec(
            select(StoreModel).where(
                StoreModel.status == store_status.value,
                StoreModel.address.ilike("%Hồ Chí Minh%"),
            )
        )
        return [self._to_domain(item) for item in result.all()]

    async def get_stores_by_city(self, city: str) -> List[Store]:
        result = await self.session.exec(
            select(StoreModel).where(
                StoreModel.status == "OPEN",
                StoreModel.address.ilike("%Hồ Chí Minh%"),
                StoreModel.address.ilike(f"%{city}%"),
            )
        )
        return [self._to_domain(item) for item in result.all()]

    async def get_all_active(self) -> List[Store]:
        return await self.get_stores_by_status(type("Status", (), {"value": "OPEN"})())

    async def create_store(self, store: Store) -> Store:
        item = StoreModel(
            id=store.id,
            brand=store.brand,
            store_name=store.store_name,
            address=store.store_address,
            latitude=store.latitude,
            longitude=store.longitude,
            phone_number=store.phone_number,
            source_url=store.source_url,
            map_url=store.map_url,
            location_precision=store.location_precision,
            status=store.store_status.value,
            created_at=store.created_at,
        )
        self.session.add(item)
        await self.session.commit()
        return store

    async def update_store(self, store: Store) -> Store:
        item = await self.session.get(StoreModel, store.id)
        if not item:
            raise ValueError("store_not_found")
        item.brand = store.brand
        item.store_name = store.store_name
        item.address = store.store_address
        item.latitude = store.latitude
        item.longitude = store.longitude
        item.phone_number = store.phone_number
        item.source_url = store.source_url
        item.map_url = store.map_url
        item.location_precision = store.location_precision
        item.status = store.store_status.value
        await self.session.commit()
        return store

    async def delete_store(self, store_id: UUID) -> None:
        item = await self.session.get(StoreModel, store_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()