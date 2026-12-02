from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.part import Part
from app.database.models.part_db import PartModel


class PartRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: PartModel) -> Part:
        values = item.model_dump()
        values["part_id"] = values.pop("id")
        return Part(**values)

    async def get_all_parts(self) -> List[Part]:
        result = await self.session.exec(select(PartModel))
        return [self._to_domain(item) for item in result.all()]

    async def get_part_by_name(self, part_name: str) -> List[Part]:
        result = await self.session.exec(select(PartModel).where(PartModel.part_name.ilike(f"%{part_name}%")))
        return [self._to_domain(item) for item in result.all()]

    async def get_part_by_id(self, part_id: UUID) -> Optional[Part]:
        item = await self.session.get(PartModel, part_id)
        return self._to_domain(item) if item else None

    async def create_part(self, part: Part) -> Part:
        item = PartModel(
            id=part.part_id,
            brand=part.brand,
            part_name=part.part_name,
            base_price=part.base_price,
            source_url=part.source_url,
            price_is_estimate=part.price_is_estimate,
            price_checked_at=part.price_checked_at,
            image_url=part.image_url,
            created_at=part.created_at,
        )
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_part(self, part: Part) -> Part:
        item = await self.session.get(PartModel, part.part_id)
        if not item:
            raise ValueError("part_not_found")
        item.part_name = part.part_name
        item.brand = part.brand
        item.base_price = part.base_price
        item.source_url = part.source_url
        item.price_is_estimate = part.price_is_estimate
        item.price_checked_at = part.price_checked_at
        item.image_url = part.image_url
        item.created_at = part.created_at
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def delete_part(self, part_id: UUID) -> None:
        item = await self.session.get(PartModel, part_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def get_by_id(self, part_id: UUID) -> Optional[Part]:
        return await self.get_part_by_id(part_id)

    async def get_all(self) -> List[Part]:
        return await self.get_all_parts()

    async def create(self, part: Part) -> Part:
        return await self.create_part(part)

    async def update(self, part: Part) -> Part:
        return await self.update_part(part)