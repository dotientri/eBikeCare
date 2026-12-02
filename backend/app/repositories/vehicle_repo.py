from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.vehicle import Vehicle
from app.database.models.vehicle_db import VehicleModel


class VehicleRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: VehicleModel) -> Vehicle:
        values = item.model_dump()
        values["vehicle_id"] = values.pop("id")
        return Vehicle(**values)

    async def get_all_vehicles(self) -> List[Vehicle]:
        result = await self.session.exec(select(VehicleModel))
        return [self._to_domain(item) for item in result.all()]

    async def get_vehicle_by_id(self, vehicle_id: str) -> Optional[Vehicle]:
        item = await self.session.get(VehicleModel, UUID(vehicle_id))
        return self._to_domain(item) if item else None

    async def get_vehicle_by_frame_number(self, frame_number: str) -> Optional[Vehicle]:
        result = await self.session.exec(select(VehicleModel).where(VehicleModel.frame_number == frame_number))
        item = result.first()
        return self._to_domain(item) if item else None

    async def get_vehicles_by_owner_id(self, owner_id: str) -> List[Vehicle]:
        owner_uuid = owner_id if isinstance(owner_id, UUID) else UUID(owner_id)
        result = await self.session.exec(select(VehicleModel).where(VehicleModel.owner_id == owner_uuid))
        return [self._to_domain(item) for item in result.all()]

    async def create_vehicle(self, vehicle: Vehicle) -> Vehicle:
        item = VehicleModel(
            id=vehicle.vehicle_id,
            owner_id=vehicle.owner_id,
            frame_number=vehicle.frame_number,
            vehicle_brand=vehicle.vehicle_brand,
            vehicle_model=vehicle.vehicle_model,
            photo_url=vehicle.photo_url,
            battery_health=vehicle.battery_health,
            purchase_date=vehicle.purchase_date,
            warranty_expiry=vehicle.warranty_expiry,
            odometer_km=vehicle.odometer_km,
            created_at=vehicle.created_at,
        )
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_vehicle(self, vehicle: Vehicle) -> Vehicle:
        item = await self.session.get(VehicleModel, vehicle.vehicle_id)
        if not item:
            raise ValueError("vehicle_not_found")
        item.owner_id = vehicle.owner_id
        item.frame_number = vehicle.frame_number
        item.vehicle_brand = vehicle.vehicle_brand
        item.vehicle_model = vehicle.vehicle_model
        item.photo_url = vehicle.photo_url
        item.battery_health = vehicle.battery_health
        item.purchase_date = vehicle.purchase_date
        item.warranty_expiry = vehicle.warranty_expiry
        item.odometer_km = vehicle.odometer_km
        item.created_at = vehicle.created_at
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def delete_vehicle(self, vehicle_id: str) -> None:
        item = await self.session.get(VehicleModel, UUID(vehicle_id))
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def get_by_id(self, vehicle_id: UUID) -> Optional[Vehicle]:
        return await self.get_vehicle_by_id(str(vehicle_id))

    async def get_by_frame_number(self, frame_number: str) -> Optional[Vehicle]:
        return await self.get_vehicle_by_frame_number(frame_number)

    async def get_by_owner(self, owner_id: UUID) -> List[Vehicle]:
        return await self.get_vehicles_by_owner_id(str(owner_id))

    async def create(self, vehicle: Vehicle) -> Vehicle:
        return await self.create_vehicle(vehicle)

    async def update(self, vehicle: Vehicle) -> Vehicle:
        return await self.update_vehicle(vehicle)