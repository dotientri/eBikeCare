from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.part_repo import PartRepository
from app.presentation.schemas.part_schema import PartCreate, PartResponse
from app.use_cases.part_use_case import PartUseCase

router = APIRouter(prefix="/parts", tags=["Parts"])


def get_part_use_case(session: AsyncSession = Depends(get_session)) -> PartUseCase:
    return PartUseCase(PartRepository(session))


@router.get("/", response_model=List[PartResponse])
async def get_all_parts(use_case: PartUseCase = Depends(get_part_use_case)):
    return await use_case.get_all_parts()


@router.get("/{part_id}", response_model=PartResponse)
async def get_part_by_id(part_id: UUID, use_case: PartUseCase = Depends(get_part_use_case)):
    part = await use_case.get_part_by_id(part_id)
    if not part:
        raise HTTPException(status_code=404, detail="part_not_found")
    return part


@router.get("/search/{part_name}", response_model=List[PartResponse])
async def search_parts_by_name(part_name: str, use_case: PartUseCase = Depends(get_part_use_case)):
    return await use_case.get_part_by_name(part_name)


@router.post("/", response_model=PartResponse)
async def create_part(data: PartCreate, use_case: PartUseCase = Depends(get_part_use_case)):
    part = use_case.part_repo._to_domain if hasattr(use_case.part_repo, "_to_domain") else None
    from app.domain.models.part import Part
    from uuid import uuid4
    from datetime import datetime

    entity = Part(
        part_id=uuid4(),
        part_name=data.part_name,
        base_price=data.base_price,
        created_at=datetime.utcnow(),
    )
    return await use_case.create_part(entity)


@router.put("/{part_id}", response_model=PartResponse)
async def update_part(part_id: UUID, data: PartCreate, use_case: PartUseCase = Depends(get_part_use_case)):
    part = await use_case.get_part_by_id(part_id)
    if not part:
        raise HTTPException(status_code=404, detail="part_not_found")
    part.part_name = data.part_name
    part.base_price = data.base_price
    return await use_case.update_part(part)


@router.delete("/{part_id}")
async def delete_part(part_id: UUID, use_case: PartUseCase = Depends(get_part_use_case)):
    await use_case.delete_part(part_id)
    return {"detail": "deleted"}
