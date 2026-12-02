from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class MaintenanceReminderModel(SQLModel, table=True):
    __tablename__ = "maintenance_reminders"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: UUID = Field(foreign_key="users.id", index=True)
    vehicle_id: UUID = Field(foreign_key="vehicles.id", index=True)
    title: str = Field(max_length=120)
    due_date: date | None = None
    due_odometer_km: int | None = Field(default=None, ge=0)
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SupportRequestModel(SQLModel, table=True):
    __tablename__ = "support_requests"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: UUID = Field(foreign_key="users.id", index=True)
    subject: str = Field(max_length=150)
    message: str = Field(max_length=4000)
    status: str = Field(default="OPEN", max_length=30)
    response: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
