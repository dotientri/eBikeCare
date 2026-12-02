from typing import List

from app.repositories.store_repo import StoreRepository
from app.models.store import Store
from app.models.store_status import StoreStatus


class StoreService:
    def __init__(self, store_repo: StoreRepository):
        self.store_repo = store_repo

    async def get_active_stores(self, city: str | None = None) -> List[Store]:
        if city:
            return await self.store_repo.get_stores_by_city(city)
        return await self.store_repo.get_stores_by_status(StoreStatus.OPEN)

    async def get_all_stores(self) -> List[Store]:
        return await self.store_repo.get_all_stores()

    async def get_store_by_id(self, store_id) -> Store | None:
        return await self.store_repo.get_store_by_id(store_id)

    async def get_store_by_name(self, store_name: str) -> Store | None:
        return await self.store_repo.get_store_by_name(store_name)

    async def create_store(self, store: Store) -> Store:
        return await self.store_repo.create_store(store)

    async def update_store(self, store: Store) -> Store:
        return await self.store_repo.update_store(store)

    async def delete_store(self, store_id) -> None:
        await self.store_repo.delete_store(store_id)

    async def get_stores_by_status(self, status: StoreStatus) -> List[Store]:
        return await self.store_repo.get_stores_by_status(status)