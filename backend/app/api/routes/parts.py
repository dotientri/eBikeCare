from typing import List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models.part_db import PartModel
from app.database.models.part_review_db import PartReviewModel
from app.database.models.user_db import UserModel
from app.database.session import get_session
from app.repositories.part_repo import PartRepository
from app.schemas.part_schema import (
    PartCreate,
    PartResponse,
    PartReviewCreate,
    PartReviewItem,
    PartReviewsResponse,
)
from app.services.part_service import PartService
from app.api.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/parts", tags=["Parts"])


def get_part_service(session: AsyncSession = Depends(get_session)) -> PartService:
    return PartService(PartRepository(session))


@router.get("/", response_model=List[PartResponse])
async def get_all_parts(service: PartService = Depends(get_part_service)):
    return await service.get_all_parts()


@router.get("/{part_id}", response_model=PartResponse)
async def get_part_by_id(part_id: UUID, service: PartService = Depends(get_part_service)):
    part = await service.get_part_by_id(part_id)
    if not part:
        raise HTTPException(status_code=404, detail="part_not_found")
    return part


@router.get("/{part_id}/reviews", response_model=PartReviewsResponse)
async def get_part_reviews(
    part_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if not await session.get(PartModel, part_id):
        raise HTTPException(status_code=404, detail="part_not_found")

    rows = (
        await session.exec(
            select(PartReviewModel, UserModel.full_name)
            .join(UserModel, UserModel.id == PartReviewModel.user_id)
            .where(PartReviewModel.part_id == part_id)
            .order_by(PartReviewModel.created_at.desc())
        )
    ).all()
    reviews = [
        PartReviewItem(
            id=review.id,
            reviewer_name=name,
            rating=review.rating,
            comment=review.comment,
            created_at=review.created_at,
            is_mine=review.user_id == current_user.id,
        )
        for review, name in rows
    ]
    my_review = next(
        (review for review in rows if review[0].user_id == current_user.id),
        None,
    )
    average = sum(review.rating for review, _ in rows) / len(rows) if rows else 0
    return PartReviewsResponse(
        average_rating=round(average, 1),
        review_count=len(rows),
        my_rating=my_review[0].rating if my_review else None,
        my_comment=my_review[0].comment if my_review else None,
        reviews=reviews,
    )


@router.post("/{part_id}/reviews", response_model=PartReviewsResponse)
async def save_part_review(
    part_id: UUID,
    data: PartReviewCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role.lower() != "user":
        raise HTTPException(status_code=403, detail="customer_role_required")
    if not await session.get(PartModel, part_id):
        raise HTTPException(status_code=404, detail="part_not_found")

    existing_result = await session.exec(
        select(PartReviewModel).where(
            PartReviewModel.part_id == part_id,
            PartReviewModel.user_id == current_user.id,
        )
    )
    review = existing_result.first()
    if review is None:
        review = PartReviewModel(
            part_id=part_id,
            user_id=current_user.id,
            rating=data.rating,
            comment=data.comment,
        )
        session.add(review)
    else:
        review.rating = data.rating
        review.comment = data.comment
        review.updated_at = datetime.now(timezone.utc)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="review_update_conflict") from None

    return await get_part_reviews(part_id, session, current_user)


@router.get("/search/{part_name}", response_model=List[PartResponse])
async def search_parts_by_name(part_name: str, service: PartService = Depends(get_part_service)):
    return await service.get_part_by_name(part_name)


@router.post("/", response_model=PartResponse)
async def create_part(
    data: PartCreate,
    service: PartService = Depends(get_part_service),
    _: UserModel = Depends(require_admin),
):
    from app.models.part import Part
    from uuid import uuid4
    entity = Part(
        part_id=uuid4(),
        part_name=data.part_name,
        base_price=data.base_price,
        source_url=data.source_url,
        image_url=data.image_url,
        created_at=datetime.now(timezone.utc),
        brand=data.brand,
        price_is_estimate=data.price_is_estimate,
        price_checked_at=(
            datetime.now(timezone.utc)
            if data.base_price is not None and not data.price_is_estimate
            else None
        ),
    )
    return await service.create_part(entity)


@router.put("/{part_id}", response_model=PartResponse)
async def update_part(
    part_id: UUID,
    data: PartCreate,
    service: PartService = Depends(get_part_service),
    _: UserModel = Depends(require_admin),
):
    part = await service.get_part_by_id(part_id)
    if not part:
        raise HTTPException(status_code=404, detail="part_not_found")
    part.part_name = data.part_name
    part.brand = data.brand
    part.base_price = data.base_price
    part.source_url = data.source_url
    part.image_url = data.image_url
    part.price_is_estimate = data.price_is_estimate
    part.price_checked_at = (
        datetime.now(timezone.utc)
        if data.base_price is not None and not data.price_is_estimate
        else None
    )
    return await service.update_part(part)


@router.delete("/{part_id}")
async def delete_part(
    part_id: UUID,
    service: PartService = Depends(get_part_service),
    _: UserModel = Depends(require_admin),
):
    await service.delete_part(part_id)
    return {"detail": "deleted"}
