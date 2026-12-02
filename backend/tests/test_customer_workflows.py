from datetime import datetime, timedelta
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
import jwt
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.models.appointment_status import AppointmentStatus
from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.database.models.user_db import UserModel
from app.api.dependencies import get_current_user
from app.api.routes.appointments import complete_service
from app.schemas.appointment_schema import (
    AppointmentCreate,
    QuoteUpdate,
    ServiceCompletionCreate,
)
from app.schemas.customer_tools_schema import (
    MaintenanceReminderCreate,
    SupportRequestCreate,
)
from app.schemas.vehicle_schema import VehicleCreate
from app.services.appointment_service import AppointmentService
from app.services.vehicle_service import VehicleService


class FakeAppointmentRepository:
    def __init__(self):
        self.appointments = {}

    async def create_appointment(self, appointment):
        self.appointments[appointment.appointment_id] = appointment
        return appointment

    async def get_by_id(self, appointment_id):
        return self.appointments.get(appointment_id)

    async def update_appointment(self, appointment):
        self.appointments[appointment.appointment_id] = appointment
        return appointment

    async def update_appointment_status(self, appointment_id, status):
        appointment = self.appointments[appointment_id]
        appointment.current_status = status
        return appointment


@pytest.mark.asyncio
async def test_booking_and_quote_approval_workflow():
    repository = FakeAppointmentRepository()
    service = AppointmentService(repository)
    appointment = await service.schedule_appointment(
        uuid4(),
        AppointmentCreate(
            store_id=uuid4(),
            vehicle_id=uuid4(),
            schedule_time=datetime.now() + timedelta(days=1),
            service_type="Kiểm tra pin",
            odometer_km=3500,
            notes="Kiểm tra tiếng động",
        ),
    )
    assert appointment.current_status == AppointmentStatus.PENDING
    assert appointment.service_type == "Kiểm tra pin"
    assert appointment.odometer_km == 3500

    quoted = await service.set_quote(appointment.appointment_id, 350000, "Thay má phanh")
    assert quoted.quote_status == "PENDING"
    assert quoted.current_status == AppointmentStatus.WAITING_FOR_APPROVAL

    approved = await service.decide_quote(appointment.appointment_id, True)
    assert approved.quote_status == "APPROVED"
    assert approved.current_status == AppointmentStatus.IN_PROGRESS


@pytest.mark.asyncio
async def test_declined_quote_cancels_appointment():
    repository = FakeAppointmentRepository()
    service = AppointmentService(repository)
    appointment = await service.schedule_appointment(
        uuid4(),
        AppointmentCreate(
            store_id=uuid4(),
            vehicle_id=uuid4(),
            schedule_time=datetime.now() + timedelta(days=1),
        ),
    )
    await service.set_quote(appointment.appointment_id, 100000, None)
    declined = await service.decide_quote(appointment.appointment_id, False)
    assert declined.quote_status == "DECLINED"
    assert declined.current_status == AppointmentStatus.CANCELLED


@pytest.mark.asyncio
async def test_staff_status_transitions_are_limited_to_valid_workflow():
    repository = FakeAppointmentRepository()
    service = AppointmentService(repository)
    appointment = await service.schedule_appointment(
        uuid4(),
        AppointmentCreate(
            store_id=uuid4(),
            vehicle_id=uuid4(),
            schedule_time=datetime.now() + timedelta(days=1),
        ),
    )

    in_progress = await service.update_status(
        appointment.appointment_id,
        AppointmentStatus.IN_PROGRESS,
    )
    assert in_progress.current_status == AppointmentStatus.IN_PROGRESS
    with pytest.raises(ValueError, match="appointment_status_transition_not_allowed"):
        await service.update_status(
            appointment.appointment_id,
            AppointmentStatus.COMPLETED,
        )


def test_inventory_quantity_must_not_be_negative():
    from app.schemas.store_inventory_schema import StoreInventoryCreate

    with pytest.raises(ValueError):
        StoreInventoryCreate(store_id=uuid4(), part_id=uuid4(), stock_quantity=-1)


def test_maintenance_and_support_input_validation():
    with pytest.raises(ValueError, match="reminder_due_date_or_odometer_required"):
        MaintenanceReminderCreate(
            owner_id=uuid4(),
            vehicle_id=uuid4(),
            title="Bảo dưỡng",
        )
    with pytest.raises(ValueError):
        SupportRequestCreate(
            owner_id=uuid4(),
            subject="Pin",
            message="ngắn",
        )


class FakeVehicleRepository:
    def __init__(self):
        self.vehicle = None

    async def get_vehicle_by_frame_number(self, frame_number):
        return None

    async def create_vehicle(self, vehicle):
        self.vehicle = vehicle
        return vehicle

    async def get_vehicle_by_id(self, vehicle_id):
        return self.vehicle

    async def update_vehicle(self, vehicle):
        self.vehicle = vehicle
        return vehicle


@pytest.mark.asyncio
async def test_vehicle_warranty_and_odometer():
    repository = FakeVehicleRepository()
    service = VehicleService(repository)
    vehicle = await service.register_vehicle(
        VehicleCreate(
            owner_id=uuid4(),
            frame_number="DB-123",
            vehicle_model="Quantum",
            battery_health=97,
            odometer_km=1000,
        )
    )
    assert vehicle.odometer_km == 1000
    assert vehicle.warranty_expiry is None

    updated = await service.update_odometer(str(vehicle.vehicle_id), 1200)
    assert updated.odometer_km == 1200
    with pytest.raises(ValueError, match="odometer_cannot_decrease"):
        await service.update_odometer(str(vehicle.vehicle_id), 1100)


def test_quote_amount_must_not_be_negative():
    with pytest.raises(ValueError):
        QuoteUpdate(amount=-1)


@pytest.mark.asyncio
async def test_completing_repair_creates_invoice_and_completes_appointment():
    appointment_id = uuid4()
    appointment = type(
        "Appointment",
        (),
        {
            "id": appointment_id,
            "store_id": uuid4(),
            "current_status": AppointmentStatus.IN_PROGRESS,
            "quote_status": "APPROVED",
            "quote_amount": 350000,
        },
    )()

    class FakeResult:
        def first(self):
            return None

    class FakeSession:
        def __init__(self):
            self.added = []
            self.committed = False

        async def get(self, _model, _record_id):
            return appointment

        async def exec(self, _statement):
            return FakeResult()

        def add(self, item):
            self.added.append(item)

        async def commit(self):
            self.committed = True

        async def refresh(self, _item):
            pass

    session = FakeSession()
    manager = UserModel(
        id=uuid4(),
        full_name="Store manager",
        password_hash="unused",
        role="store_manager",
        store_id=appointment.store_id,
    )
    diagnosis = "Kiểm tra phanh và phát hiện má phanh mòn."
    work_performed = "Thay má phanh và chạy thử an toàn."
    invoice = await complete_service(
        appointment_id,
        ServiceCompletionCreate(
            total_amount=300000,
            diagnosis=diagnosis,
            work_performed=work_performed,
        ),
        session,
        manager,
    )

    assert invoice.appointment_id == appointment_id
    assert invoice.total_amount == 300000
    assert appointment.current_status == AppointmentStatus.COMPLETED
    assert session.committed
    assert len(session.added) == 2
    log = next(item for item in session.added if hasattr(item, "completed_by"))
    assert log.completed_by == manager.id
    assert log.diagnosis == diagnosis
    assert log.work_performed == work_performed


@pytest.mark.asyncio
async def test_final_amount_cannot_exceed_approved_quote():
    appointment_id = uuid4()
    appointment = type(
        "Appointment",
        (),
        {
            "id": appointment_id,
            "store_id": uuid4(),
            "current_status": AppointmentStatus.IN_PROGRESS,
            "quote_status": "APPROVED",
            "quote_amount": 100000,
        },
    )()

    class FakeSession:
        async def get(self, _model, _record_id):
            return appointment

    manager = UserModel(
        id=uuid4(),
        full_name="Store manager",
        password_hash="unused",
        role="store_manager",
        store_id=appointment.store_id,
    )
    with pytest.raises(HTTPException) as error:
        await complete_service(
            appointment_id,
            ServiceCompletionCreate(total_amount=100001),
            FakeSession(),
            manager,
        )
    assert error.value.status_code == 409


@pytest.mark.asyncio
async def test_customer_api_requires_a_valid_bearer_token():
    with pytest.raises(HTTPException) as error:
        await get_current_user(None, object())
    assert error.value.status_code == 401

    user = UserModel(
        id=uuid4(),
        full_name="Test customer",
        password_hash="unused",
        role="user",
    )
    token = jwt.encode(
        {
            "sub": str(user.id),
            "role": user.role,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )

    class FakeSession:
        async def get(self, _model, user_id):
            return user if user_id == user.id else None

    authenticated = await get_current_user(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token),
        FakeSession(),
    )
    assert authenticated.id == user.id
