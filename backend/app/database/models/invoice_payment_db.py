from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class InvoicePaymentModel(SQLModel, table=True):
    __tablename__ = "invoice_payments"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    appointment_id: UUID = Field(
        foreign_key="appointments.id",
        unique=True,
        index=True,
    )
    invoice_id: UUID = Field(
        foreign_key="services_log.id",
        unique=True,
        index=True,
    )
    amount: float = Field(ge=0)
    payment_method: str = Field(max_length=20)
    payment_status: str = Field(default="PENDING", max_length=20)
    transfer_reference: str | None = Field(default=None, unique=True, max_length=40)
    sepay_transaction_id: int | None = Field(default=None, unique=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    paid_at: datetime | None = None
