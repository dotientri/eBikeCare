from app.domain.models.part import Part
from app.domain.interfaces.i_part_repository import IPartRepository
from typing import List

class PartUseCase:
    def __init__(self, part_repo: IPartRepository):
        self.part_repo = part_repo

    async def get_all_parts(self) -> List[Part]:
        return await self.part_repo.get_all()