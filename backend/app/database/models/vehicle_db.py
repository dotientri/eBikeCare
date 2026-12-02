from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import date, datetime, timezone

class VehicleModel(SQLModel, table=True):
    __tablename__ = "vehicles"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: UUID = Field(foreign_key="users.id")
    frame_number: str = Field(max_length=50, unique=True)
    vehicle_brand: str = Field(default="Chưa xác định", max_length=80)
    vehicle_model: Optional[str] = Field(default=None, max_length=100)
    photo_url: Optional[str] = Field(default=None, max_length=500)
    battery_health: int
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    odometer_km: int = Field(default=0, ge=0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))