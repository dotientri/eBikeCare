
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from backend.app.domain.models.appointment import Appointment
from backend.app.domain.models.appointment_status import AppointmentStatus


class IAppointmentRepository(ABC):
    @abstractmethod
    async def get_appointments_by_user_id(self, user_id: UUID) -> Optional[Appointment]:
        pass
    @abstractmethod
    async def get_appointments_by_store_id(self, store_id: UUID) -> List[Appointment]:
        pass
    @abstractmethod
    async def get_appointments_by_vehicle_id(self, vehicle_id: UUID) -> Optional[Appointment]:
        pass
    @abstractmethod
    async def get_appointments_by_status_and_store(self, status: AppointmentStatus, store_id: UUID) -> List[Appointment]:
        pass
    @abstractmethod
    async def create_appointment(self, appointment: Appointment) -> Appointment:
        pass
    @abstractmethod
    async def update_appointment(self, appointment: Appointment) -> Appointment:
        pass
    @abstractmethod
    async def update_appointment_status(self, appointment_id: UUID, new_status: AppointmentStatus) -> Appointment:
        pass
    @abstractmethod
    async def delete_appointment(self, appointment_id: UUID) -> None:
        pass