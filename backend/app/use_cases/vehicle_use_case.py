from datetime import datetime
from typing import List
from uuid import UUID, uuid4

from app.domain.interfaces.i_vehicle_repository import IVehicleRepository
from app.domain.models.vehicle import Vehicle
from app.presentation.schemas.vehicle_schema import VehicleCreate


class VehicleUseCase:
    def __init__(self, vehicle_repo: IVehicleRepository):
        self.vehicle_repo = vehicle_repo

    async def register_vehicle(self, data: VehicleCreate) -> Vehicle:
        existing_vehicle = await self.vehicle_repo.get_vehicle_by_frame_number(data.frame_number)
        if existing_vehicle:
            raise ValueError("Frame_number_already_exists")

        vehicle = Vehicle(
            vehicle_id=uuid4(),
            owner_id=data.owner_id,
            frame_number=data.frame_number,
            vehicle_model=data.vehicle_model,
            photo_url=data.photo_url,
            battery_health=data.battery_health,
            created_at=datetime.utcnow(),
        )
        return await self.vehicle_repo.create_vehicle(vehicle)

    async def get_customer_vehicles(self, owner_id: UUID) -> List[Vehicle]:
        return await self.vehicle_repo.get_vehicles_by_owner_id(owner_id)

    async def get_vehicle_by_frame_number(self, frame_number: str) -> Vehicle | None:
        return await self.vehicle_repo.get_vehicle_by_frame_number(frame_number)

    async def get_all_vehicles(self) -> List[Vehicle]:
        return await self.vehicle_repo.get_all_vehicles()

    async def get_vehicle_by_id(self, vehicle_id: UUID) -> Vehicle | None:
        return await self.vehicle_repo.get_vehicle_by_id(str(vehicle_id))

    async def update_vehicle(self, vehicle: Vehicle) -> Vehicle:
        return await self.vehicle_repo.update_vehicle(vehicle)

    async def delete_vehicle(self, vehicle_id: UUID) -> None:
        await self.vehicle_repo.delete_vehicle(str(vehicle_id))