from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class InvoicePaymentCreate(BaseModel):
    payment_method: Literal["CASH", "SEPAY"]


class InvoicePaymentResponse(BaseModel):
    invoice_id: UUID
    payment_method: str | None = None
    payment_status: str = "UNPAID"
    payment_mode: Literal["TEST", "LIVE"] = "LIVE"
    transfer_reference: str | None = None
    qr_url: str | None = None
    bank_name: str | None = None
    account_number: str | None = None
    account_name: str | None = None
    paid_at: datetime | None = None


class SepayWebhookPayload(BaseModel):
    id: int = Field(gt=0)
    accountNumber: str | None = None
    code: str | None = None
    content: str | None = None
    transferType: Literal["in", "out"]
    transferAmount: Decimal = Field(ge=0)
