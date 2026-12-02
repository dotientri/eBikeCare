from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.repositories.appointment_repo import AppointmentRepository
from app.models.appointment import Appointment
from app.models.appointment_status import AppointmentStatus
from app.schemas.appointment_schema import AppointmentCreate
from app.schemas.appointment_schema import AppointmentAdminUpdate


class AppointmentService:
    def __init__(self, appointment_repo: AppointmentRepository):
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
            created_at=datetime.now(timezone.utc),
            service_type=data.service_type,
            odometer_km=data.odometer_km,
        )
        return await self.appointment_repo.create_appointment(appointment)

    async def update_status(self, appointment_id: UUID, status: AppointmentStatus) -> Appointment:
        appointment = await self.get_appointment_by_id(appointment_id)
        if not appointment:
            raise ValueError("appointment_not_found")
        current = appointment.current_status
        allowed_transitions = {
            AppointmentStatus.PENDING: {
                AppointmentStatus.IN_PROGRESS,
                AppointmentStatus.CANCELLED,
            },
            AppointmentStatus.IN_PROGRESS: {AppointmentStatus.CANCELLED},
        }
        if status == current:
            return appointment
        if status not in allowed_transitions.get(current, set()):
            raise ValueError("appointment_status_transition_not_allowed")
        return await self.appointment_repo.update_appointment_status(appointment_id, status)

    async def update_schedule(
        self,
        appointment_id: UUID,
        data: AppointmentAdminUpdate,
    ) -> Appointment:
        appointment = await self.get_appointment_by_id(appointment_id)
        if not appointment:
            raise ValueError("appointment_not_found")
        if appointment.current_status != AppointmentStatus.PENDING:
            raise ValueError("only_pending_appointments_can_be_edited")
        appointment.schedule_time = data.schedule_time
        appointment.service_type = data.service_type
        appointment.odometer_km = data.odometer_km
        appointment.notes = data.notes
        return await self.appointment_repo.update_appointment(appointment)

    async def set_quote(
        self,
        appointment_id: UUID,
        amount: float,
        notes: str | None,
    ) -> Appointment:
        appointment = await self.get_appointment_by_id(appointment_id)
        if not appointment:
            raise ValueError("appointment_not_found")
        appointment.quote_amount = amount
        appointment.quote_notes = notes
        appointment.quote_status = "PENDING"
        appointment.current_status = AppointmentStatus.WAITING_FOR_APPROVAL
        return await self.appointment_repo.update_appointment(appointment)

    async def decide_quote(
        self,
        appointment_id: UUID,
        approved: bool,
    ) -> Appointment:
        appointment = await self.get_appointment_by_id(appointment_id)
        if not appointment or appointment.quote_status != "PENDING":
            raise ValueError("quote_not_available")
        appointment.quote_status = "APPROVED" if approved else "DECLINED"
        appointment.current_status = (
            AppointmentStatus.IN_PROGRESS
            if approved
            else AppointmentStatus.CANCELLED
        )
        return await self.appointment_repo.update_appointment(appointment)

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