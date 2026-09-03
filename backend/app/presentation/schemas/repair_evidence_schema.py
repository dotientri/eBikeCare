from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class RepairEvidenceCreate(BaseModel):
    appointment_id: UUID
    part_name: str = Field(..., max_length=100)
    photo_url: str = Field(..., max_length=500)
    uploaded_by: Optional[UUID] = None

class RepairEvidenceResponse(BaseModel):
    id: UUID
    appointment_id: UUID
    part_name: str
    photo_url: str
    uploaded_by: Optional[UUID]
    uploaded_at: datetime

    class Config:
        from_attributes = True