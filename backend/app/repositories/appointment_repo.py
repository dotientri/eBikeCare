from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.appointment import Appointment
from app.models.appointment_status import AppointmentStatus
from app.database.models.appointment_db import AppointmentModel


class AppointmentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: AppointmentModel) -> Appointment:
        values = item.model_dump()
        values["appointment_id"] = values.pop("id")
        values["current_status"] = AppointmentStatus(values["current_status"])
        return Appointment(**values)

    async def get_appointments_by_user_id(self, user_id: UUID) -> List[Appointment]:
        result = await self.session.exec(select(AppointmentModel).where(AppointmentModel.customer_id == user_id))
        return [self._to_domain(item) for item in result.all()]

    async def get_appointments_by_store_id(self, store_id: UUID) -> List[Appointment]:
        result = await self.session.exec(select(AppointmentModel).where(AppointmentModel.store_id == store_id))
        return [self._to_domain(item) for item in result.all()]

    async def get_appointments_by_vehicle_id(self, vehicle_id: UUID) -> List[Appointment]:
        result = await self.session.exec(select(AppointmentModel).where(AppointmentModel.vehicle_id == vehicle_id))
        return [self._to_domain(item) for item in result.all()]

    async def get_appointments_by_status_and_store(self, status: AppointmentStatus, store_id: UUID) -> List[Appointment]:
        result = await self.session.exec(
            select(AppointmentModel).where(
                AppointmentModel.store_id == store_id,
                AppointmentModel.current_status == status.value,
            )
        )
        return [self._to_domain(item) for item in result.all()]

    async def create_appointment(self, appointment: Appointment) -> Appointment:
        data = appointment.__dict__.copy()
        data["id"] = data.pop("appointment_id")
        data["current_status"] = appointment.current_status.value
        item = AppointmentModel(**data)
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_appointment(self, appointment: Appointment) -> Appointment:
        item = await self.session.get(AppointmentModel, appointment.appointment_id)
        if not item:
            raise ValueError("appointment_not_found")
        item.customer_id = appointment.customer_id
        item.store_id = appointment.store_id
        item.vehicle_id = appointment.vehicle_id
        item.schedule_time = appointment.schedule_time
        item.current_status = appointment.current_status.value
        item.notes = appointment.notes
        item.service_type = appointment.service_type
        item.odometer_km = appointment.odometer_km
        item.quote_amount = appointment.quote_amount
        item.quote_notes = appointment.quote_notes
        item.quote_status = appointment.quote_status
        item.created_at = appointment.created_at
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_appointment_status(self, appointment_id: UUID, new_status: AppointmentStatus) -> Appointment:
        item = await self.session.get(AppointmentModel, appointment_id)
        if not item:
            raise ValueError("appointment_not_found")
        item.current_status = new_status.value
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def delete_appointment(self, appointment_id: UUID) -> None:
        item = await self.session.get(AppointmentModel, appointment_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def get_by_id(self, appointment_id: UUID) -> Optional[Appointment]:
        item = await self.session.get(AppointmentModel, appointment_id)
        return self._to_domain(item) if item else None

    async def get_by_customer(self, customer_id: UUID) -> List[Appointment]:
        return await self.get_appointments_by_user_id(customer_id)

    async def get_by_store_and_status(self, store_id: UUID, status: AppointmentStatus) -> List[Appointment]:
        return await self.get_appointments_by_status_and_store(status, store_id)

    async def create(self, appointment: Appointment) -> Appointment:
        return await self.create_appointment(appointment)

    async def update_status(self, appointment_id: UUID, new_status: AppointmentStatus) -> Appointment:
        return await self.update_appointment_status(appointment_id, new_status)