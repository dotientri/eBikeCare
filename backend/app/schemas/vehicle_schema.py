from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import date, datetime

class VehicleCreate(BaseModel):
    owner_id: UUID
    frame_number: str = Field(..., max_length=50)
    vehicle_brand: str = Field(default="Chưa xác định", max_length=80)
    vehicle_model: Optional[str] = Field(default=None, max_length=100)
    photo_url: Optional[str] = Field(default=None, max_length=500)
    battery_health: int = Field(default=100, ge=0, le=100)
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    odometer_km: int = Field(default=0, ge=0)

class VehicleOdometerUpdate(BaseModel):
    odometer_km: int = Field(ge=0)

class VehicleResponse(BaseModel):
    id: UUID
    owner_id: UUID
    frame_number: str
    vehicle_brand: str = "Chưa xác định"
    vehicle_model: Optional[str]
    photo_url: Optional[str]
    battery_health: int
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    odometer_km: int = 0
    created_at: datetime

    class Config:
        from_attributes = True