from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class VehicleCreate(BaseModel):
    owner_id: UUID
    frame_number: str = Field(..., max_length=50)
    vehicle_model: Optional[str] = Field(default=None, max_length=100)
    photo_url: Optional[str] = Field(default=None, max_length=500)
    battery_health: int

class VehicleResponse(BaseModel):
    id: UUID
    owner_id: UUID
    frame_number: str
    vehicle_model: Optional[str]
    photo_url: Optional[str]
    battery_health: int
    created_at: datetime

    class Config:
        from_attributes = True