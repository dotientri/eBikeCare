from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.store_inventory_repo import StoreInventoryRepository
from app.presentation.schemas.store_inventory_schema import StoreInventoryCreate, StoreInventoryResponse
from app.use_cases.store_inventory_use_case import StoreInventoryUseCase

router = APIRouter(prefix="/store-inventory", tags=["Store Inventory"])


def get_store_inventory_use_case(session: AsyncSession = Depends(get_session)) -> StoreInventoryUseCase:
    return StoreInventoryUseCase(StoreInventoryRepository(session))


@router.get("/store/{store_id}", response_model=List[StoreInventoryResponse])
async def get_inventory_by_store(store_id: UUID, use_case: StoreInventoryUseCase = Depends(get_store_inventory_use_case)):
    return await use_case.get_inventory_by_store(store_id)


@router.get("/store/{store_id}/part/{part_id}", response_model=StoreInventoryResponse)
async def get_inventory_by_store_and_part(store_id: UUID, part_id: UUID, use_case: StoreInventoryUseCase = Depends(get_store_inventory_use_case)):
    inventory = await use_case.get_inventory_by_store_and_part(store_id, part_id)
    if not inventory:
        raise HTTPException(status_code=404, detail="inventory_not_found")
    return inventory


@router.post("/", response_model=StoreInventoryResponse)
async def create_inventory(data: StoreInventoryCreate, use_case: StoreInventoryUseCase = Depends(get_store_inventory_use_case)):
    from app.domain.models.store_inventory import StoreInventory
    from datetime import datetime

    entity = StoreInventory(
        inventory_id=uuid4(),
        store_id=data.store_id,
        part_id=data.part_id,
        stock_quantity=data.stock_quantity,
        last_updated=datetime.utcnow(),
    )
    return await use_case.create_inventory(entity)


@router.patch("/store/{store_id}/part/{part_id}", response_model=StoreInventoryResponse)
async def update_inventory_quantity(store_id: UUID, part_id: UUID, quantity: int, use_case: StoreInventoryUseCase = Depends(get_store_inventory_use_case)):
    return await use_case.update_inventory(store_id, part_id, quantity)


@router.delete("/{inventory_id}")
async def delete_inventory(inventory_id: UUID, use_case: StoreInventoryUseCase = Depends(get_store_inventory_use_case)):
    await use_case.delete_inventory(inventory_id)
    return {"detail": "deleted"}
