from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class MaintenanceReminderCreate(BaseModel):
    owner_id: UUID
    vehicle_id: UUID
    title: str = Field(min_length=2, max_length=120)
    due_date: date | None = None
    due_odometer_km: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def require_due_condition(self):
        if self.due_date is None and self.due_odometer_km is None:
            raise ValueError("reminder_due_date_or_odometer_required")
        return self


class MaintenanceReminderResponse(BaseModel):
    id: UUID
    owner_id: UUID
    vehicle_id: UUID
    title: str
    due_date: date | None
    due_odometer_km: int | None
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class SupportRequestCreate(BaseModel):
    owner_id: UUID
    subject: str = Field(min_length=3, max_length=150)
    message: str = Field(min_length=10, max_length=4000)


class SupportRequestResponse(BaseModel):
    id: UUID
    owner_id: UUID
    subject: str
    message: str
    status: str
    response: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class SupportRequestReply(BaseModel):
    status: str = Field(pattern=r"^(IN_PROGRESS|RESOLVED)$")
    response: str = Field(min_length=2, max_length=4000)


class InvoiceResponse(BaseModel):
    invoice_number: UUID
    appointment_id: UUID
    total_amount: float
    issued_at: datetime
    payment_status: str = "UNPAID"
