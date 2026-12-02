from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from datetime import datetime, timezone

from app.database.session import get_session
from app.repositories.store_repo import StoreRepository
from app.services.store_service import StoreService
from app.schemas.store_schema import StoreCreate, StoreResponse
from app.models.store import Store
from app.models.store_status import StoreStatus
from app.api.dependencies import require_admin
from app.database.models.user_db import UserModel
from app.database.models.store_db import StoreModel

router = APIRouter(prefix="/stores", tags=["Stores"])

def get_store_service(session: AsyncSession = Depends(get_session)) -> StoreService:
    repo = StoreRepository(session)
    return StoreService(repo)


@router.get("/", response_model=List[StoreResponse])
async def get_all_stores(service: StoreService = Depends(get_store_service)):
    return await service.get_all_stores()


@router.get("/active", response_model=List[StoreResponse])
async def get_active_stores(
    city: str | None = Query(default=None, min_length=2, max_length=80),
    service: StoreService = Depends(get_store_service),
):
    return await service.get_active_stores(city)


@router.get("/status/{status}", response_model=List[StoreResponse])
async def get_stores_by_status(status: StoreStatus, service: StoreService = Depends(get_store_service)):
    return await service.get_stores_by_status(status)


@router.get("/name/{store_name}", response_model=StoreResponse)
async def get_store_by_name(store_name: str, service: StoreService = Depends(get_store_service)):
    store = await service.get_store_by_name(store_name)
    if not store:
        raise ValueError("store_not_found")
    return store


@router.get("/{store_id}", response_model=StoreResponse)
async def get_store_by_id(store_id: UUID, service: StoreService = Depends(get_store_service)):
    store = await service.get_store_by_id(store_id)
    if not store:
        raise ValueError("store_not_found")
    return store


@router.post("/", response_model=StoreResponse)
async def create_store(
    data: StoreCreate,
    service: StoreService = Depends(get_store_service),
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    count = await session.exec(
        select(StoreModel.id).where(
            StoreModel.address.ilike("%Hồ Chí Minh%")
        )
    )
    if len(count.all()) >= 10:
        raise HTTPException(status_code=409, detail="store_limit_reached")
    from uuid import uuid4
    store = Store(
        id=uuid4(),
        store_name=data.store_name,
        brand=data.brand,
        store_address=data.address,
        store_phone_number="",
        store_status=data.status,
        latitude=data.latitude,
        longitude=data.longitude,
        phone_number=data.phone_number,
        source_url=data.source_url,
        map_url=data.map_url,
        location_precision=data.location_precision,
        created_at=datetime.now(timezone.utc),
    )
    return await service.create_store(store)


@router.put("/{store_id}", response_model=StoreResponse)
async def update_store(
    store_id: UUID,
    data: StoreCreate,
    service: StoreService = Depends(get_store_service),
    _: UserModel = Depends(require_admin),
):
    store = await service.get_store_by_id(store_id)
    if not store:
        raise ValueError("store_not_found")
    store.store_name = data.store_name
    store.brand = data.brand
    store.store_address = data.address
    store.store_status = data.status
    store.latitude = data.latitude
    store.longitude = data.longitude
    store.phone_number = data.phone_number
    store.source_url = data.source_url
    store.map_url = data.map_url
    store.location_precision = data.location_precision
    return await service.update_store(store)


@router.delete("/{store_id}")
async def delete_store(
    store_id: UUID,
    service: StoreService = Depends(get_store_service),
    _: UserModel = Depends(require_admin),
):
    await service.delete_store(store_id)
    return {"detail": "deleted"}
