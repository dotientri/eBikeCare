from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class ServiceLogModel(SQLModel, table=True):
    __tablename__ = "services_log"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    appointment_id: UUID = Field(foreign_key="appointments.id")
    total_amount: float = Field(default=0.0)
    completed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_by: Optional[UUID] = Field(default=None, foreign_key="users.id")
    diagnosis: Optional[str] = None
    work_performed: Optional[str] = None