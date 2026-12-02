from datetime import datetime, timezone
from typing import List
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import ensure_store_access, get_current_user
from app.database.models.store_inventory_db import StoreInventoryModel
from app.database.models.user_db import UserModel
from app.database.models.part_db import PartModel
from app.database.models.store_db import StoreModel
from app.database.session import get_session
from app.models.store_inventory import StoreInventory
from app.repositories.store_inventory_repo import StoreInventoryRepository
from app.schemas.store_inventory_schema import (
    StoreInventoryCreate,
    StoreInventoryResponse,
)
from app.services.store_inventory_service import StoreInventoryService

router = APIRouter(prefix="/store-inventory", tags=["Store Inventory"])


def get_store_inventory_service(
    session: AsyncSession = Depends(get_session),
) -> StoreInventoryService:
    return StoreInventoryService(StoreInventoryRepository(session))


def _ensure_store_read_access(user: UserModel, store_id: UUID) -> None:
    if user.role.lower() in {"admin", "staff", "store_manager"}:
        ensure_store_access(user, store_id)
    elif user.role.lower() != "user":
        raise HTTPException(status_code=403, detail="store_access_required")


def _ensure_inventory_manager(user: UserModel) -> None:
    if user.role.lower() not in {"admin", "store_manager"}:
        raise HTTPException(status_code=403, detail="inventory_manager_required")


@router.get("/store/{store_id}", response_model=List[StoreInventoryResponse])
async def get_inventory_by_store(
    store_id: UUID,
    service: StoreInventoryService = Depends(get_store_inventory_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_store_read_access(current_user, store_id)
    return await service.get_inventory_by_store(store_id)


@router.get(
    "/store/{store_id}/part/{part_id}",
    response_model=StoreInventoryResponse,
)
async def get_inventory_by_store_and_part(
    store_id: UUID,
    part_id: UUID,
    service: StoreInventoryService = Depends(get_store_inventory_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_store_read_access(current_user, store_id)
    inventory = await service.get_inventory_by_store_and_part(store_id, part_id)
    if not inventory:
        raise HTTPException(status_code=404, detail="inventory_not_found")
    return inventory


@router.post("/", response_model=StoreInventoryResponse)
async def create_inventory(
    data: StoreInventoryCreate,
    service: StoreInventoryService = Depends(get_store_inventory_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_inventory_manager(current_user)
    ensure_store_access(current_user, data.store_id)
    if not await session.get(StoreModel, data.store_id):
        raise HTTPException(status_code=404, detail="store_not_found")
    if not await session.get(PartModel, data.part_id):
        raise HTTPException(status_code=404, detail="part_not_found")
    entity = StoreInventory(
        inventory_id=uuid4(),
        store_id=data.store_id,
        part_id=data.part_id,
        stock_quantity=data.stock_quantity,
        last_updated=datetime.now(timezone.utc),
    )
    try:
        return await service.create_inventory(entity)
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(status_code=409, detail="inventory_already_exists") from error


@router.patch(
    "/store/{store_id}/part/{part_id}",
    response_model=StoreInventoryResponse,
)
async def update_inventory_quantity(
    store_id: UUID,
    part_id: UUID,
    quantity: int = Query(ge=0),
    service: StoreInventoryService = Depends(get_store_inventory_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_inventory_manager(current_user)
    ensure_store_access(current_user, store_id)
    try:
        return await service.update_inventory(store_id, part_id, quantity)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.delete("/{inventory_id}")
async def delete_inventory(
    inventory_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="admin_required")
    inventory = await session.get(StoreInventoryModel, inventory_id)
    if not inventory:
        raise HTTPException(status_code=404, detail="inventory_not_found")
    ensure_store_access(current_user, inventory.store_id)
    await StoreInventoryRepository(session).delete_store_inventory(inventory_id)
    return {"detail": "deleted"}
