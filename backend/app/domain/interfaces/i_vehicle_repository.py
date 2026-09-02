
from abc import ABC, abstractmethod
from ast import List
from typing import Optional

from backend.app.domain.models.vehicle import Vehicle


class IVehicleRepository(ABC):
    @abstractmethod
    async def get_all_vehicles(self) -> List[Vehicle]:
        pass
    @abstractmethod
    async def get_vehicle_by_id(self, vehicle_id: str) -> List[Vehicle]:
        pass
    @abstractmethod
    async def get_vehicle_by_frame_number(self, frame_number: str) -> Optional[Vehicle]:
        pass
    @abstractmethod
    async def get_vehicles_by_owner_id(self, owner_id: str) -> List[Vehicle]:
        pass
    @abstractmethod
    async def create_vehicle(self, vehicle: Vehicle) -> Vehicle:
        pass
    @abstractmethod
    async def update_vehicle(self, vehicle: Vehicle) -> Vehicle:
        pass
    @abstractmethod
    async def delete_vehicle(self, vehicle_id: str) -> None:
        pass
    