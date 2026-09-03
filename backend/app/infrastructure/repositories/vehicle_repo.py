from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_vehicle_repository import IVehicleRepository
from app.domain.models.vehicle import Vehicle
from app.infrastructure.db.models.vehicle_db import VehicleModel

class VehicleRepository(IVehicleRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, vehicle_id: UUID) -> Optional[Vehicle]:
        statement = select(VehicleModel).where(VehicleModel.id == vehicle_id)
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        return Vehicle(**db_obj.model_dump())

    async def get_by_frame_number(self, frame_number: str) -> Optional[Vehicle]:
        statement = select(VehicleModel).where(VehicleModel.frame_number == frame_number)
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        return Vehicle(**db_obj.model_dump())

    async def get_by_owner(self, owner_id: UUID) -> List[Vehicle]:
        statement = select(VehicleModel).where(VehicleModel.owner_id == owner_id)
        result = await self.session.exec(statement)
        return [Vehicle(**obj.model_dump()) for obj in result.all()]

    async def create(self, vehicle: Vehicle) -> Vehicle:
        db_obj = VehicleModel(**vehicle.__dict__)
        self.session.add(db_obj)
        await self.session.commit()
        return vehicle

    async def update(self, vehicle: Vehicle) -> Vehicle:
        db_obj = VehicleModel(**vehicle.__dict__)
        await self.session.merge(db_obj)
        await self.session.commit()
        return vehicle