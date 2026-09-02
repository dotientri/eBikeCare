
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from backend.app.domain.models import part
from backend.app.domain.models.part import Part

class IPartRepository(ABC):
    @abstractmethod
    async def get_all_parts(self) -> List[Part]:
        pass
    
    @abstractmethod
    async def get_part_by_name(self, part_name: str) -> List[Part]:
        pass
    
    @abstractmethod
    async def get_part_by_id(self, part_id: UUID) -> List[Part]:
        pass

    @abstractmethod
    async def create_part(self, part: Part) -> Part:
        pass

    @abstractmethod
    async def update_part(self, part: Part) -> Part:
        pass

    @abstractmethod
    async def delete_part(self, part_id: UUID) -> None:
        pass