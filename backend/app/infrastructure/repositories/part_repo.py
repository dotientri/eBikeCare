from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_part_repository import IPartRepository
from app.domain.models.part import Part
from app.infrastructure.db.models.part_db import PartModel

class PartRepository(IPartRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, part_id: UUID) -> Optional[Part]:
        statement = select(PartModel).where(PartModel.id == part_id)
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        return Part(**db_obj.model_dump())

    async def get_all(self) -> List[Part]:
        statement = select(PartModel)
        result = await self.session.exec(statement)
        return [Part(**obj.model_dump()) for obj in result.all()]

    async def create(self, part: Part) -> Part:
        db_obj = PartModel(**part.__dict__)
        self.session.add(db_obj)
        await self.session.commit()
        return part

    async def update(self, part: Part) -> Part:
        db_obj = PartModel(**part.__dict__)
        await self.session.merge(db_obj)
        await self.session.commit()
        return part