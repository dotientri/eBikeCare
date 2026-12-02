from pydantic import BaseModel, Field, model_validator
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.appointment_status import AppointmentStatus

class AppointmentCreate(BaseModel):
    store_id: UUID
    vehicle_id: UUID
    schedule_time: datetime
    notes: Optional[str] = None
    service_type: str = Field(default="Kiểm tra tổng quát", min_length=2, max_length=120)
    odometer_km: Optional[int] = Field(default=None, ge=0)

class AdminAppointmentCreate(AppointmentCreate):
    customer_id: UUID


class AppointmentAdminUpdate(BaseModel):
    schedule_time: datetime
    service_type: str = Field(min_length=2, max_length=120)
    odometer_km: Optional[int] = Field(default=None, ge=0)
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: UUID
    customer_id: UUID
    store_id: UUID
    vehicle_id: UUID
    schedule_time: datetime
    current_status: AppointmentStatus
    notes: Optional[str]
    service_type: str = "Kiểm tra tổng quát"
    odometer_km: Optional[int] = None
    quote_amount: Optional[float] = None
    quote_notes: Optional[str] = None
    quote_status: str = "NOT_SET"
    created_at: datetime

    class Config:
        from_attributes = True


class QuoteDecision(BaseModel):
    approved: bool


class QuoteUpdate(BaseModel):
    amount: float = Field(ge=0)
    notes: Optional[str] = None


class ServicePartUse(BaseModel):
    part_id: UUID
    quantity: int = Field(gt=0)
    price_applied: float = Field(ge=0)


class ServiceCompletionCreate(BaseModel):
    total_amount: float = Field(ge=0)
    details: list[ServicePartUse] = Field(default_factory=list)
    diagnosis: str | None = Field(default=None, max_length=4000)
    work_performed: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def service_parts_must_be_unique(self):
        part_ids = [item.part_id for item in self.details]
        if len(part_ids) != len(set(part_ids)):
            raise ValueError("duplicate_service_part")
        return self