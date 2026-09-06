from typing import List
from uuid import UUID

from app.domain.interfaces.i_part_repository import IPartRepository
from app.domain.models.part import Part


class PartUseCase:
    def __init__(self, part_repo: IPartRepository):
        self.part_repo = part_repo

    async def get_all_parts(self) -> List[Part]:
        return await self.part_repo.get_all_parts()

    async def get_part_by_id(self, part_id: UUID) -> Part | None:
        return await self.part_repo.get_part_by_id(part_id)

    async def get_part_by_name(self, part_name: str) -> List[Part]:
        return await self.part_repo.get_part_by_name(part_name)

    async def create_part(self, part: Part) -> Part:
        return await self.part_repo.create_part(part)

    async def update_part(self, part: Part) -> Part:
        return await self.part_repo.update_part(part)

    async def delete_part(self, part_id: UUID) -> None:
        await self.part_repo.delete_part(part_id)