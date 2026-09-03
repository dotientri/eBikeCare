from app.domain.models.vehicle import Vehicle
from app.domain.interfaces.i_vehicle_repository import IVehicleRepository
from app.presentation.schemas.vehicle_schema import VehicleCreate
from typing import List
from uuid import uuid4, UUID
from datetime import datetime

class VehicleUseCase:
    def __init__(self, vehicle_repo: IVehicleRepository):
        self.vehicle_repo = vehicle_repo

    async def register_vehicle(self, data: VehicleCreate) -> Vehicle:
        existing_vehicle = await self.vehicle_repo.get_by_frame_number(data.frame_number)
        if existing_vehicle:
            raise ValueError("Frame_number_already_exists")

        vehicle = Vehicle(
            id=uuid4(),
            owner_id=data.owner_id,
            frame_number=data.frame_number,
            vehicle_model=data.vehicle_model,
            battery_health=data.battery_health,
            created_at=datetime.utcnow()
        )
        return await self.vehicle_repo.create(vehicle)

    async def get_customer_vehicles(self, owner_id: UUID) -> List[Vehicle]:
        return await self.vehicle_repo.get_by_owner(owner_id)