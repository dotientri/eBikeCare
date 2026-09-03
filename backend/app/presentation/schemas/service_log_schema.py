from pydantic import BaseModel
from typing import List
from uuid import UUID
from datetime import datetime

class ServiceDetailCreate(BaseModel):
    part_id: UUID
    quantity: int
    price_applied: float

class ServiceLogCreate(BaseModel):
    appointment_id: UUID
    total_amount: float
    details: List[ServiceDetailCreate]

class ServiceDetailResponse(BaseModel):
    id: UUID
    service_log_id: UUID
    part_id: UUID
    quantity: int
    price_applied: float

    class Config:
        from_attributes = True

class ServiceLogResponse(BaseModel):
    id: UUID
    appointment_id: UUID
    total_amount: float
    completed_at: datetime

    class Config:
        from_attributes = True