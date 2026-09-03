from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.store_inventory_repo import StoreRepository
from app.use_cases.store_use_case import StoreUseCase
from app.presentation.schemas.store_schema import StoreResponse

router = APIRouter(prefix="/stores", tags=["Stores"])

def get_store_use_case(session: AsyncSession = Depends(get_session)) -> StoreUseCase:
    repo = StoreRepository(session)
    return StoreUseCase(repo)

@router.get("/active", response_model=List[StoreResponse])
async def get_active_stores(
    use_case: StoreUseCase = Depends(get_store_use_case)
):
    return await use_case.get_active_stores()