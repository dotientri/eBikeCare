from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from datetime import datetime

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.store_repo import StoreRepository
from app.use_cases.store_use_case import StoreUseCase
from app.presentation.schemas.store_schema import StoreCreate, StoreResponse
from app.domain.models.store import Store
from app.domain.models.store_status import StoreStatus

router = APIRouter(prefix="/stores", tags=["Stores"])

def get_store_use_case(session: AsyncSession = Depends(get_session)) -> StoreUseCase:
    repo = StoreRepository(session)
    return StoreUseCase(repo)


@router.get("/", response_model=List[StoreResponse])
async def get_all_stores(use_case: StoreUseCase = Depends(get_store_use_case)):
    return await use_case.get_all_stores()


@router.get("/{store_id}", response_model=StoreResponse)
async def get_store_by_id(store_id: UUID, use_case: StoreUseCase = Depends(get_store_use_case)):
    store = await use_case.get_store_by_id(store_id)
    if not store:
        raise ValueError("store_not_found")
    return store


@router.get("/name/{store_name}", response_model=StoreResponse)
async def get_store_by_name(store_name: str, use_case: StoreUseCase = Depends(get_store_use_case)):
    store = await use_case.get_store_by_name(store_name)
    if not store:
        raise ValueError("store_not_found")
    return store


@router.get("/status/{status}", response_model=List[StoreResponse])
async def get_stores_by_status(status: StoreStatus, use_case: StoreUseCase = Depends(get_store_use_case)):
    return await use_case.get_stores_by_status(status)


@router.post("/", response_model=StoreResponse)
async def create_store(data: StoreCreate, use_case: StoreUseCase = Depends(get_store_use_case)):
    from uuid import uuid4
    store = Store(
        id=uuid4(),
        store_name=data.store_name,
        store_address=data.address,
        store_phone_number="",
        store_status=data.status,
        latitude=data.latitude,
        longitude=data.longitude,
        created_at=datetime.utcnow(),
    )
    return await use_case.create_store(store)


@router.put("/{store_id}", response_model=StoreResponse)
async def update_store(store_id: UUID, data: StoreCreate, use_case: StoreUseCase = Depends(get_store_use_case)):
    store = await use_case.get_store_by_id(store_id)
    if not store:
        raise ValueError("store_not_found")
    store.store_name = data.store_name
    store.store_address = data.address
    store.store_status = data.status
    store.latitude = data.latitude
    store.longitude = data.longitude
    return await use_case.update_store(store)


@router.delete("/{store_id}")
async def delete_store(store_id: UUID, use_case: StoreUseCase = Depends(get_store_use_case)):
    await use_case.delete_store(store_id)
    return {"detail": "deleted"}

@router.get("/active", response_model=List[StoreResponse])
async def get_active_stores(
    use_case: StoreUseCase = Depends(get_store_use_case)
):
    return await use_case.get_active_stores()