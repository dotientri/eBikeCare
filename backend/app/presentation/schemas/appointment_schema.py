from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.domain.models.appointment_status import AppointmentStatus

class AppointmentCreate(BaseModel):
    store_id: UUID
    vehicle_id: UUID
    schedule_time: datetime
    notes: Optional[str] = None

class AppointmentResponse(BaseModel):
    id: UUID
    customer_id: UUID
    store_id: UUID
    vehicle_id: UUID
    schedule_time: datetime
    current_status: AppointmentStatus
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True