from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.domain.models.appointment_status import AppointmentStatus

@dataclass
class Appointment:
    appointment_id: UUID
    customer_id: UUID
    store_id: UUID
    vehicle_id: UUID
    schedule_time: datetime
    current_status: AppointmentStatus
    notes: Optional[str]
    created_at: datetime