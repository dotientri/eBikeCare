from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.api.routes import payments
from app.database.models.appointment_db import AppointmentModel
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.user_db import UserModel
from app.schemas.payment_schema import InvoicePaymentCreate


class _Result:
    def __init__(self, row=None):
        self.row = row

    def first(self):
        return self.row


class _Session:
    def __init__(self, appointment, invoice, payment=None):
        self.appointment = appointment
        self.results = [_Result(invoice), _Result(payment)]
        self.added = []
        self.committed = False

    async def get(self, model, _record_id):
        if model is AppointmentModel:
            return self.appointment
        return None

    async def exec(self, _statement):
        return self.results.pop(0) if self.results else _Result()

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.committed = True

    async def refresh(self, _item):
        pass


def _invoice_context():
    customer_id = uuid4()
    appointment_id = uuid4()
    invoice_id = uuid4()
    appointment = SimpleNamespace(id=appointment_id, customer_id=customer_id)
    invoice = SimpleNamespace(
        id=invoice_id,
        appointment_id=appointment_id,
        total_amount=250000,
    )
    customer = UserModel(
        id=customer_id,
        full_name="Test customer",
        password_hash="unused",
        role="user",
    )
    return appointment, invoice, customer


@pytest.mark.asyncio
async def test_test_mode_payment_creation_stays_unpaid_and_has_no_bank_qr(
    monkeypatch,
):
    monkeypatch.setattr(payments, "PAYMENT_TEST_MODE", True)
    monkeypatch.setattr(payments.secrets, "randbelow", lambda _limit: 1234)
    appointment, invoice, customer = _invoice_context()
    session = _Session(appointment, invoice)

    response = await payments.choose_invoice_payment(
        appointment.id,
        InvoicePaymentCreate(payment_method="SEPAY"),
        session,
        customer,
    )

    assert response.payment_mode == "TEST"
    assert response.payment_status == "UNPAID"
    assert response.qr_url is None
    assert response.account_number is None
    assert session.added[0].payment_status == "UNPAID"
    assert session.added[0].transfer_reference == "EBC00001234"


@pytest.mark.asyncio
async def test_existing_legacy_sepay_reference_is_replaced(monkeypatch):
    monkeypatch.setattr(payments, "PAYMENT_TEST_MODE", True)
    monkeypatch.setattr(payments.secrets, "randbelow", lambda _limit: 5678)
    appointment, invoice, customer = _invoice_context()
    payment = InvoicePaymentModel(
        appointment_id=appointment.id,
        invoice_id=invoice.id,
        amount=invoice.total_amount,
        payment_method="SEPAY",
        payment_status="UNPAID",
        transfer_reference=f"EBC{invoice.id.hex.upper()}",
    )
    session = _Session(appointment, invoice, payment)

    await payments.choose_invoice_payment(
        appointment.id,
        InvoicePaymentCreate(payment_method="SEPAY"),
        session,
        customer,
    )

    assert payment.transfer_reference == "EBC00005678"


@pytest.mark.asyncio
async def test_test_settlement_requires_explicit_action_and_enabled_mode(monkeypatch):
    monkeypatch.setattr(payments, "PAYMENT_TEST_MODE", True)
    appointment, invoice, customer = _invoice_context()
    payment = InvoicePaymentModel(
        appointment_id=appointment.id,
        invoice_id=invoice.id,
        amount=invoice.total_amount,
        payment_method="SEPAY",
        payment_status="UNPAID",
        transfer_reference="EBC00001234",
    )
    session = _Session(appointment, invoice, payment)

    response = await payments.settle_test_payment(
        appointment.id,
        session,
        customer,
    )

    assert response.payment_status == "PAID"
    assert payment.paid_at is not None
    assert session.committed

    monkeypatch.setattr(payments, "PAYMENT_TEST_MODE", False)
    with pytest.raises(HTTPException) as error:
        await payments.settle_test_payment(appointment.id, session, customer)
    assert error.value.status_code == 404
