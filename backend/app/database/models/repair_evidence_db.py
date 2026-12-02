from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class RepairEvidenceModel(SQLModel, table=True):
    __tablename__ = "repair_evidences"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    appointment_id: UUID = Field(foreign_key="appointments.id")
    part_name: str = Field(max_length=100)
    photo_url: str = Field(max_length=500)
    uploaded_by: Optional[UUID] = Field(default=None, foreign_key="users.id")
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))