from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class AppointmentModel(SQLModel, table=True):
    __tablename__ = "appointments"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    customer_id: UUID = Field(foreign_key="users.id")
    store_id: UUID = Field(foreign_key="stores.id")
    vehicle_id: UUID = Field(foreign_key="vehicles.id")
    schedule_time: datetime
    current_status: str = Field(default="PENDING")
    notes: Optional[str] = Field(default=None)
    service_type: str = Field(default="Kiểm tra tổng quát", max_length=120)
    odometer_km: Optional[int] = Field(default=None, ge=0)
    quote_amount: Optional[float] = Field(default=None, ge=0)
    quote_notes: Optional[str] = None
    quote_status: str = Field(default="NOT_SET", max_length=30)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))