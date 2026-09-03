from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

class AppointmentModel(SQLModel, table=True):
    __tablename__ = "appointments"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    customer_id: UUID = Field(foreign_key="users.id")
    store_id: UUID = Field(foreign_key="stores.id")
    vehicle_id: UUID = Field(foreign_key="vehicles.id")
    schedule_time: datetime
    current_status: str = Field(default="PENDING")
    notes: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)