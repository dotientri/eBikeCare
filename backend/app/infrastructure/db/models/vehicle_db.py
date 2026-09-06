from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

class VehicleModel(SQLModel, table=True):
    __tablename__ = "vehicles"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: UUID = Field(foreign_key="users.id")
    frame_number: str = Field(max_length=50, unique=True)
    vehicle_model: Optional[str] = Field(default=None, max_length=100)
    photo_url: Optional[str] = Field(default=None, max_length=500)
    battery_health: int
    created_at: datetime = Field(default_factory=datetime.utcnow)