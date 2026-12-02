from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.appointment_status import AppointmentStatus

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
    service_type: str = "Kiểm tra tổng quát"
    odometer_km: Optional[int] = None
    quote_amount: Optional[float] = None
    quote_notes: Optional[str] = None
    quote_status: str = "NOT_SET"

    @property
    def id(self) -> UUID:
        return self.appointment_id