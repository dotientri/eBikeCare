from pydantic import BaseModel, Field
from typing import List
from uuid import UUID
from datetime import datetime

class ServiceDetailCreate(BaseModel):
    part_id: UUID
    quantity: int = Field(gt=0)
    price_applied: float = Field(ge=0)

class ServiceLogCreate(BaseModel):
    appointment_id: UUID
    total_amount: float = Field(ge=0)
    details: List[ServiceDetailCreate]
    diagnosis: str | None = Field(default=None, max_length=4000)
    work_performed: str | None = Field(default=None, max_length=4000)

class ServiceLogAmountUpdate(BaseModel):
    total_amount: float = Field(ge=0)

class ServiceDetailResponse(BaseModel):
    id: UUID
    service_log_id: UUID
    part_id: UUID
    part_name: str | None = None
    quantity: int
    price_applied: float

    class Config:
        from_attributes = True

class ServiceLogResponse(BaseModel):
    id: UUID
    appointment_id: UUID
    total_amount: float
    completed_at: datetime
    completed_by: UUID | None = None
    completed_by_name: str | None = None
    diagnosis: str | None = None
    work_performed: str | None = None
    service_type: str | None = None
    appointment_notes: str | None = None
    customer_name: str | None = None
    vehicle_name: str | None = None
    frame_number: str | None = None
    odometer_km: int | None = None
    store_name: str | None = None
    details: List[ServiceDetailResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True