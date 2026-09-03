from app.domain.models.appointment import Appointment
from app.domain.models.appointment_status import AppointmentStatus
from app.domain.interfaces.i_appointment_repository import IAppointmentRepository
from app.presentation.schemas.appointment_schema import AppointmentCreate
from uuid import uuid4, UUID
from datetime import datetime

class AppointmentUseCase:
    def __init__(self, appointment_repo: IAppointmentRepository):
        self.appointment_repo = appointment_repo

    async def schedule_appointment(self, customer_id: UUID, data: AppointmentCreate) -> Appointment:
        appointment = Appointment(
            id=uuid4(),
            customer_id=customer_id,
            store_id=data.store_id,
            vehicle_id=data.vehicle_id,
            schedule_time=data.schedule_time,
            current_status=AppointmentStatus.PENDING,
            notes=data.notes,
            created_at=datetime.utcnow()
        )
        return await self.appointment_repo.create(appointment)

    async def update_status(self, appointment_id: UUID, status: AppointmentStatus) -> Appointment:
        return await self.appointment_repo.update_status(appointment_id, status)