from datetime import datetime
from uuid import UUID, uuid4

from app.domain.interfaces.i_appointment_repository import IAppointmentRepository
from app.domain.models.appointment import Appointment
from app.domain.models.appointment_status import AppointmentStatus
from app.presentation.schemas.appointment_schema import AppointmentCreate


class AppointmentUseCase:
    def __init__(self, appointment_repo: IAppointmentRepository):
        self.appointment_repo = appointment_repo

    async def schedule_appointment(self, customer_id: UUID, data: AppointmentCreate) -> Appointment:
        appointment = Appointment(
            appointment_id=uuid4(),
            customer_id=customer_id,
            store_id=data.store_id,
            vehicle_id=data.vehicle_id,
            schedule_time=data.schedule_time,
            current_status=AppointmentStatus.PENDING,
            notes=data.notes,
            created_at=datetime.utcnow(),
        )
        return await self.appointment_repo.create_appointment(appointment)

    async def update_status(self, appointment_id: UUID, status: AppointmentStatus) -> Appointment:
        return await self.appointment_repo.update_appointment_status(appointment_id, status)

    async def get_appointment_by_id(self, appointment_id: UUID):
        return await self.appointment_repo.get_by_id(appointment_id)

    async def get_appointments_by_user_id(self, user_id: UUID):
        return await self.appointment_repo.get_appointments_by_user_id(user_id)

    async def get_appointments_by_store_id(self, store_id: UUID):
        return await self.appointment_repo.get_appointments_by_store_id(store_id)

    async def get_appointments_by_vehicle_id(self, vehicle_id: UUID):
        return await self.appointment_repo.get_appointments_by_vehicle_id(vehicle_id)

    async def get_appointments_by_status_and_store(self, status: AppointmentStatus, store_id: UUID):
        return await self.appointment_repo.get_appointments_by_status_and_store(status, store_id)

    async def delete_appointment(self, appointment_id: UUID) -> None:
        await self.appointment_repo.delete_appointment(appointment_id)