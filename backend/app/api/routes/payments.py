import hashlib
import hmac
import json
import logging
import re
import secrets
import time
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import urlencode
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import (
    ensure_store_access,
    get_current_user,
    require_support_staff,
)
from app.core.config import (
    PAYMENT_TEST_MODE,
    SEPAY_ACCOUNT_NAME,
    SEPAY_ACCOUNT_NUMBER,
    SEPAY_BANK,
    SEPAY_WEBHOOK_SECRET,
)
from app.database.models.appointment_db import AppointmentModel
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.service_log_db import ServiceLogModel
from app.database.models.user_db import UserModel
from app.database.session import get_session
from app.schemas.payment_schema import (
    InvoicePaymentCreate,
    InvoicePaymentResponse,
    SepayWebhookPayload,
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Payments"])


def _sepay_is_configured() -> bool:
    return all(
        (
            SEPAY_BANK,
            SEPAY_ACCOUNT_NUMBER,
            SEPAY_ACCOUNT_NAME,
            SEPAY_WEBHOOK_SECRET,
        )
    )


def _qr_url(amount: float, reference: str) -> str:
    return "https://vietqr.app/img?" + urlencode(
        {
            "acc": SEPAY_ACCOUNT_NUMBER,
            "bank": SEPAY_BANK,
            "amount": str(round(amount)),
            "des": reference,
            "template": "compact",
            "showinfo": "true",
            "holder": SEPAY_ACCOUNT_NAME,
            "store": "eBikeCare",
        }
    )


async def _new_transfer_reference(session: AsyncSession) -> str:
    for _ in range(10):
        reference = f"EBC{secrets.randbelow(100_000_000):08d}"
        existing = await session.exec(
            select(InvoicePaymentModel.id).where(
                InvoicePaymentModel.transfer_reference == reference
            )
        )
        if existing.first() is None:
            return reference
    raise HTTPException(
        status_code=503,
        detail="sepay_transfer_reference_unavailable",
    )


def _payment_response(
    invoice_id: UUID,
    payment: InvoicePaymentModel | None,
) -> InvoicePaymentResponse:
    if payment is None:
        return InvoicePaymentResponse(
            invoice_id=invoice_id,
            payment_mode="TEST" if PAYMENT_TEST_MODE else "LIVE",
        )
    qr = (
        _qr_url(payment.amount, payment.transfer_reference)
        if payment.payment_method == "SEPAY"
        and payment.payment_status != "PAID"
        and payment.transfer_reference
        and not PAYMENT_TEST_MODE
        and _sepay_is_configured()
        else None
    )
    return InvoicePaymentResponse(
        invoice_id=invoice_id,
        payment_method=payment.payment_method,
        payment_status=payment.payment_status,
        payment_mode="TEST" if PAYMENT_TEST_MODE else "LIVE",
        transfer_reference=payment.transfer_reference,
        qr_url=qr,
        bank_name=(
            SEPAY_BANK
            if payment.payment_method == "SEPAY" and not PAYMENT_TEST_MODE
            else None
        ),
        account_number=(
            SEPAY_ACCOUNT_NUMBER
            if payment.payment_method == "SEPAY" and not PAYMENT_TEST_MODE
            else None
        ),
        account_name=(
            SEPAY_ACCOUNT_NAME
            if payment.payment_method == "SEPAY" and not PAYMENT_TEST_MODE
            else None
        ),
        paid_at=payment.paid_at,
    )


async def _get_customer_invoice(
    appointment_id: UUID,
    session: AsyncSession,
    current_user: UserModel,
) -> tuple[AppointmentModel, ServiceLogModel]:
    appointment = await session.get(AppointmentModel, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    if appointment.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="owner_access_required")

    result = await session.exec(
        select(ServiceLogModel).where(
            ServiceLogModel.appointment_id == appointment_id
        )
    )
    invoice = result.first()
    if not invoice:
        raise HTTPException(status_code=404, detail="invoice_not_available")
    return appointment, invoice


@router.get(
    "/invoices/appointment/{appointment_id}/payment",
    response_model=InvoicePaymentResponse,
)
async def get_invoice_payment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    _, invoice = await _get_customer_invoice(
        appointment_id,
        session,
        current_user,
    )
    result = await session.exec(
        select(InvoicePaymentModel).where(
            InvoicePaymentModel.invoice_id == invoice.id
        )
    )
    return _payment_response(invoice.id, result.first())


@router.post(
    "/invoices/appointment/{appointment_id}/payment",
    response_model=InvoicePaymentResponse,
)
async def choose_invoice_payment(
    appointment_id: UUID,
    data: InvoicePaymentCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    _, invoice = await _get_customer_invoice(
        appointment_id,
        session,
        current_user,
    )
    if invoice.total_amount <= 0:
        raise HTTPException(status_code=409, detail="invoice_amount_not_payable")
    if (
        data.payment_method == "SEPAY"
        and not PAYMENT_TEST_MODE
        and not _sepay_is_configured()
    ):
        raise HTTPException(
            status_code=503,
            detail="sepay_payment_not_configured",
        )

    result = await session.exec(
        select(InvoicePaymentModel)
        .where(InvoicePaymentModel.invoice_id == invoice.id)
        .with_for_update()
    )
    payment = result.first()
    if payment and payment.payment_status == "PAID":
        if payment.payment_method != data.payment_method:
            raise HTTPException(status_code=409, detail="invoice_already_paid")
        return _payment_response(invoice.id, payment)

    if payment is None:
        payment = InvoicePaymentModel(
            appointment_id=appointment_id,
            invoice_id=invoice.id,
            payment_method=data.payment_method,
            transfer_reference=(
                await _new_transfer_reference(session)
                if data.payment_method == "SEPAY"
                else None
            ),
            amount=invoice.total_amount,
            payment_status="UNPAID",
        )
        session.add(payment)
    else:
        payment.payment_method = data.payment_method
        payment.amount = invoice.total_amount
        if data.payment_method == "SEPAY" and not re.fullmatch(
            r"EBC[0-9]{8}",
            payment.transfer_reference or "",
        ):
            payment.transfer_reference = await _new_transfer_reference(session)

    await session.commit()
    await session.refresh(payment)
    return _payment_response(invoice.id, payment)


@router.post(
    "/invoices/appointment/{appointment_id}/test/settle",
    response_model=InvoicePaymentResponse,
)
async def settle_test_payment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if not PAYMENT_TEST_MODE:
        raise HTTPException(status_code=404, detail="payment_test_mode_disabled")
    _, invoice = await _get_customer_invoice(
        appointment_id,
        session,
        current_user,
    )
    result = await session.exec(
        select(InvoicePaymentModel)
        .where(InvoicePaymentModel.invoice_id == invoice.id)
        .with_for_update()
    )
    payment = result.first()
    if not payment or payment.payment_method != "SEPAY":
        raise HTTPException(status_code=409, detail="test_sepay_payment_not_selected")
    if payment.payment_status != "PAID":
        payment.payment_status = "PAID"
        payment.paid_at = datetime.now(timezone.utc)
        await session.commit()
        await session.refresh(payment)
    return _payment_response(invoice.id, payment)


@router.patch("/invoices/appointment/{appointment_id}/cash/confirm")
async def confirm_cash_payment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(require_support_staff),
):
    appointment = await session.get(AppointmentModel, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    ensure_store_access(current_user, appointment.store_id)
    result = await session.exec(
        select(InvoicePaymentModel)
        .where(InvoicePaymentModel.appointment_id == appointment_id)
        .with_for_update()
    )
    payment = result.first()
    if not payment or payment.payment_method != "CASH":
        raise HTTPException(status_code=409, detail="cash_payment_not_selected")
    if payment.payment_status != "PAID":
        payment.payment_status = "PAID"
        payment.paid_at = datetime.now(timezone.utc)
        await session.commit()
    return {"payment_status": payment.payment_status}


def _verify_sepay_signature(
    timestamp_header: str | None,
    signature_header: str | None,
    raw_body: bytes,
    secret: str,
    now: int | None = None,
) -> bool:
    if not timestamp_header or not signature_header:
        return False
    try:
        timestamp = int(timestamp_header)
    except ValueError:
        return False
    if abs((now if now is not None else int(time.time())) - timestamp) > 300:
        return False
    if not signature_header.startswith("sha256="):
        return False
    signed_body = str(timestamp).encode() + b"." + raw_body
    expected = "sha256=" + hmac.new(
        secret.encode(),
        signed_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


@router.post("/payments/sepay/webhook")
async def receive_sepay_webhook(
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    if not SEPAY_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="sepay_webhook_not_configured")

    body = await request.body()
    if not _verify_sepay_signature(
        request.headers.get("X-SePay-Timestamp"),
        request.headers.get("X-SePay-Signature"),
        body,
        SEPAY_WEBHOOK_SECRET,
    ):
        raise HTTPException(status_code=401, detail="invalid_sepay_signature")

    try:
        payload = SepayWebhookPayload.model_validate(json.loads(body))
    except (json.JSONDecodeError, ValueError):
        raise HTTPException(status_code=400, detail="invalid_sepay_payload")

    if payload.transferType != "in":
        return {"success": True}
    if (
        not SEPAY_ACCOUNT_NUMBER
        or payload.accountNumber != SEPAY_ACCOUNT_NUMBER
    ):
        logger.warning("Ignoring SePay payment for an unexpected bank account")
        return {"success": True}

    duplicate = await session.exec(
        select(InvoicePaymentModel).where(
            InvoicePaymentModel.sepay_transaction_id == payload.id
        )
    )
    if duplicate.first():
        return {"success": True}

    content = " ".join(
        part for part in (payload.code, payload.content) if part
    ).upper()
    reference_match = re.search(r"\bEBC[0-9]{8}\b", content)
    if not reference_match:
        return {"success": True}

    result = await session.exec(
        select(InvoicePaymentModel)
        .where(
            InvoicePaymentModel.transfer_reference == reference_match.group(0),
            InvoicePaymentModel.payment_method == "SEPAY",
        )
        .with_for_update()
    )
    payment = result.first()
    if not payment or payment.payment_status == "PAID":
        return {"success": True}
    if Decimal(str(payment.amount)) != payload.transferAmount:
        logger.warning(
            "Ignoring SePay transaction %s with an unexpected invoice amount",
            payload.id,
        )
        return {"success": True}

    payment.payment_status = "PAID"
    payment.sepay_transaction_id = payload.id
    payment.paid_at = datetime.now(timezone.utc)
    await session.commit()
    return {"success": True}
