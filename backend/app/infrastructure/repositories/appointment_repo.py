from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_appointment_repository import IAppointmentRepository
from app.domain.models.appointment import Appointment
from app.domain.models.appointment_status import AppointmentStatus
from app.infrastructure.db.models.appointment_db import AppointmentModel

class AppointmentRepository(IAppointmentRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, appointment_id: UUID) -> Optional[Appointment]:
        statement = select(AppointmentModel).where(AppointmentModel.id == appointment_id)
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        data = db_obj.model_dump()
        data['current_status'] = AppointmentStatus(data['current_status'])
        return Appointment(**data)

    async def get_by_customer(self, customer_id: UUID) -> List[Appointment]:
        statement = select(AppointmentModel).where(AppointmentModel.customer_id == customer_id)
        result = await self.session.exec(statement)
        appointments = []
        for obj in result.all():
            data = obj.model_dump()
            data['current_status'] = AppointmentStatus(data['current_status'])
            appointments.append(Appointment(**data))
        return appointments

    async def get_by_store_and_status(self, store_id: UUID, status: AppointmentStatus) -> List[Appointment]:
        statement = select(AppointmentModel).where(
            AppointmentModel.store_id == store_id,
            AppointmentModel.current_status == status.value
        )
        result = await self.session.exec(statement)
        appointments = []
        for obj in result.all():
            data = obj.model_dump()
            data['current_status'] = AppointmentStatus(data['current_status'])
            appointments.append(Appointment(**data))
        return appointments

    async def create(self, appointment: Appointment) -> Appointment:
        data = appointment.__dict__.copy()
        data['current_status'] = appointment.current_status.value
        db_obj = AppointmentModel(**data)
        self.session.add(db_obj)
        await self.session.commit()
        return appointment

    async def update_status(self, appointment_id: UUID, new_status: AppointmentStatus) -> Appointment:
        statement = select(AppointmentModel).where(AppointmentModel.id == appointment_id)
        result = await self.session.exec(statement)
        db_obj = result.first()
        db_obj.current_status = new_status.value
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        data = db_obj.model_dump()
        data['current_status'] = AppointmentStatus(data['current_status'])
        return Appointment(**data)