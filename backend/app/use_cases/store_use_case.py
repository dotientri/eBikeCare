from app.domain.models.store import Store
from app.domain.interfaces.i_store_repository import IStoreRepository
from typing import List

class StoreUseCase:
    def __init__(self, store_repo: IStoreRepository):
        self.store_repo = store_repo

    async def get_active_stores(self) -> List[Store]:
        return await self.store_repo.get_all_active()