from datetime import datetime, timezone
from typing import List
from uuid import UUID, uuid4

from app.repositories.vehicle_repo import VehicleRepository
from app.models.vehicle import Vehicle
from app.schemas.vehicle_schema import VehicleCreate


class VehicleService:
    def __init__(self, vehicle_repo: VehicleRepository):
        self.vehicle_repo = vehicle_repo

    async def register_vehicle(self, data: VehicleCreate) -> Vehicle:
        existing_vehicle = await self.vehicle_repo.get_vehicle_by_frame_number(data.frame_number)
        if existing_vehicle:
            raise ValueError("Frame_number_already_exists")

        vehicle = Vehicle(
            vehicle_id=uuid4(),
            owner_id=data.owner_id,
            frame_number=data.frame_number,
            vehicle_brand=data.vehicle_brand,
            vehicle_model=data.vehicle_model,
            photo_url=data.photo_url,
            battery_health=data.battery_health,
            created_at=datetime.now(timezone.utc),
            purchase_date=data.purchase_date,
            warranty_expiry=data.warranty_expiry,
            odometer_km=data.odometer_km,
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

    async def update_odometer(self, vehicle_id: str, odometer_km: int) -> Vehicle:
        vehicle = await self.get_vehicle_by_id(vehicle_id)
        if not vehicle:
            raise ValueError("vehicle_not_found")
        if odometer_km < vehicle.odometer_km:
            raise ValueError("odometer_cannot_decrease")
        vehicle.odometer_km = odometer_km
        return await self.vehicle_repo.update_vehicle(vehicle)

    async def delete_vehicle(self, vehicle_id: UUID) -> None:
        await self.vehicle_repo.delete_vehicle(str(vehicle_id))