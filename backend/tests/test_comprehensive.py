from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi import UploadFile

from app.domain.models.appointment_status import AppointmentStatus
from app.domain.models.part import Part
from app.domain.models.store_inventory import StoreInventory
from app.domain.models.store_status import StoreStatus
from app.domain.models.user_role import UserRole
from app.infrastructure.file_storage import ImageStorage
from app.presentation.api.response_handler import (
    handle_http_exception,
    handle_unexpected_exception,
    handle_validation_exception,
)
from app.presentation.schemas.user_schema import UserCreate
from app.presentation.schemas.vehicle_schema import VehicleCreate
from app.use_cases.appointment_use_case import AppointmentUseCase
from app.use_cases.repair_evidence_use_case import RepairEvidenceUseCase
from app.use_cases.service_log_use_case import ServiceLogUseCase
from app.use_cases.store_inventory_use_case import StoreInventoryUseCase
from app.use_cases.user_use_case import UserUseCase
from app.use_cases.vehicle_use_case import VehicleUseCase


class UserRepo:
    def __init__(self):
        self.users = {}
        self.updated = None

    async def get_user_by_email(self, email):
        return self.users.get(email.lower())

    async def get_user_by_phone_number(self, phone_number):
        return None

    async def create_user(self, user):
        self.users[user.email] = user
        return user

    async def update_user(self, user):
        self.updated = user
        self.users[user.email] = user
        return user


class VehicleRepo:
    def __init__(self):
        self.saved = None

    async def get_vehicle_by_frame_number(self, frame_number):
        return None

    async def create_vehicle(self, vehicle):
        self.saved = vehicle
        return vehicle

    async def get_vehicles_by_owner_id(self, owner_id):
        return [self.saved] if self.saved and self.saved.owner_id == owner_id else []


class InventoryRepo:
    def __init__(self, quantity=10):
        self.inventory = StoreInventory(uuid4(), uuid4(), uuid4(), quantity, datetime.now(timezone.utc))
        self.updated_quantity = None

    async def get_by_store_and_part(self, store_id, part_id):
        return self.inventory

    async def update_store_inventory(self, store_id, part_id, stock_quantity):
        self.updated_quantity = stock_quantity
        self.inventory.stock_quantity = stock_quantity
        return self.inventory


class AppointmentRepo:
    async def create_appointment(self, appointment):
        return appointment

    async def update_appointment_status(self, appointment_id, status):
        return status


class ServiceRepo:
    async def create_log_with_details(self, service_log, details):
        self.service_log = service_log
        self.details = details
        return service_log


class EvidenceRepo:
    async def create_repair_evidence(self, evidence):
        return evidence


@pytest.mark.asyncio
async def test_register_user_sends_email_otp_and_hashes_password(monkeypatch):
    monkeypatch.setattr("app.use_cases.user_use_case.OTP_SECRET", "test-otp-secret")
    sent = []

    async def sender(email, otp, expires):
        sent.append((email, otp, expires))

    repo = UserRepo()
    user = await UserUseCase(repo, otp_sender=sender).register_user(
        UserCreate(
            full_name="Test User",
            email="test@example.com",
            phone_number="0900000000",
            password="StrongPass123",
            role=UserRole.USER,
        )
    )
    assert user.password_hash != "StrongPass123"
    assert sent[0][0] == "test@example.com"
    assert len(sent[0][1]) == 6


@pytest.mark.asyncio
async def test_verify_otp_marks_user_verified(monkeypatch):
    monkeypatch.setattr("app.use_cases.user_use_case.OTP_SECRET", "test-otp-secret")
    sent = []

    async def sender(email, otp, expires):
        sent.append(otp)

    repo = UserRepo()
    use_case = UserUseCase(repo, otp_sender=sender)
    await use_case.register_user(
        UserCreate(full_name="Test User", email="test@example.com", password="StrongPass123")
    )
    verified = await use_case.verify_otp("test@example.com", sent[0])
    assert verified.is_verified is True
    assert repo.updated is verified


@pytest.mark.asyncio
async def test_verify_otp_rejects_invalid_code(monkeypatch):
    monkeypatch.setattr("app.use_cases.user_use_case.OTP_SECRET", "test-otp-secret")
    sent = []

    async def sender(email, otp, expires):
        sent.append(otp)

    use_case = UserUseCase(UserRepo(), otp_sender=sender)
    await use_case.register_user(
        UserCreate(full_name="Test User", email="test@example.com", password="StrongPass123")
    )
    with pytest.raises(ValueError, match="invalid_or_expired_otp"):
        await use_case.verify_otp("test@example.com", "000000")


@pytest.mark.asyncio
async def test_vehicle_registration_keeps_sample_photo_url():
    repo = VehicleRepo()
    vehicle = await VehicleUseCase(repo).register_vehicle(
        VehicleCreate(
            owner_id=uuid4(),
            frame_number="FRAME-001",
            vehicle_model="Electric Scooter X",
            photo_url="https://images.unsplash.com/photo-electric-scooter",
            battery_health=95,
        )
    )
    assert repo.saved.photo_url.startswith("https://")
    assert vehicle.photo_url == repo.saved.photo_url


@pytest.mark.asyncio
async def test_vehicle_duplicate_frame_is_rejected():
    class DuplicateRepo(VehicleRepo):
        async def get_vehicle_by_frame_number(self, frame_number):
            return object()

    with pytest.raises(ValueError, match="Frame_number_already_exists"):
        await VehicleUseCase(DuplicateRepo()).register_vehicle(
            VehicleCreate(owner_id=uuid4(), frame_number="DUPLICATE", battery_health=80)
        )


@pytest.mark.asyncio
async def test_inventory_consume_rejects_insufficient_stock():
    repo = InventoryRepo(quantity=2)
    with pytest.raises(ValueError, match="Not_enough_stock"):
        await StoreInventoryUseCase(repo).consume_part(uuid4(), uuid4(), 3)


@pytest.mark.asyncio
async def test_inventory_restock_rejects_negative_quantity():
    with pytest.raises(ValueError, match="quantity_must_be_positive"):
        await StoreInventoryUseCase(InventoryRepo()).restock_part(uuid4(), uuid4(), -1)


@pytest.mark.asyncio
async def test_inventory_restock_updates_quantity():
    repo = InventoryRepo(quantity=2)
    result = await StoreInventoryUseCase(repo).restock_part(uuid4(), uuid4(), 5)
    assert repo.updated_quantity == 7
    assert result.stock_quantity == 7


@pytest.mark.asyncio
async def test_schedule_appointment_defaults_to_pending():
    from app.presentation.schemas.appointment_schema import AppointmentCreate

    appointment = await AppointmentUseCase(AppointmentRepo()).schedule_appointment(
        uuid4(),
        AppointmentCreate(
            store_id=uuid4(),
            vehicle_id=uuid4(),
            schedule_time=datetime.now(timezone.utc) + timedelta(days=1),
            notes="Initial inspection",
        ),
    )
    assert appointment.current_status == AppointmentStatus.PENDING


@pytest.mark.asyncio
async def test_service_log_builds_all_detail_rows():
    from app.presentation.schemas.service_log_schema import ServiceDetailCreate, ServiceLogCreate

    repo = ServiceRepo()
    await ServiceLogUseCase(repo).create_service_record(
        ServiceLogCreate(
            appointment_id=uuid4(),
            total_amount=250.0,
            details=[
                ServiceDetailCreate(part_id=uuid4(), quantity=2, price_applied=100.0),
                ServiceDetailCreate(part_id=uuid4(), quantity=1, price_applied=50.0),
            ],
        )
    )
    assert len(repo.details) == 2
    assert all(detail.service_log_id == repo.service_log.id for detail in repo.details)


@pytest.mark.asyncio
async def test_evidence_upload_use_case_creates_url():
    from app.presentation.schemas.repair_evidence_schema import RepairEvidenceCreate

    evidence = await RepairEvidenceUseCase(EvidenceRepo()).upload_evidence(
        RepairEvidenceCreate(
            appointment_id=uuid4(),
            part_name="Battery",
            photo_url="/media/repair-evidence/sample.jpg",
        )
    )
    assert evidence.photo_url.endswith("sample.jpg")


@pytest.mark.asyncio
async def test_image_storage_accepts_and_deletes_png(tmp_path):
    storage = ImageStorage(Path(tmp_path))
    image = UploadFile(
        filename="battery.png",
        file=BytesIO(b"fake image bytes"),
        headers={"content-type": "image/png"},
    )
    url = await storage.save_evidence_image(image)
    stored_file = Path(tmp_path) / "repair-evidence" / url.rsplit("/", 1)[-1]
    assert stored_file.exists()
    await storage.delete(url)
    assert not stored_file.exists()


@pytest.mark.asyncio
async def test_image_storage_rejects_unknown_type(tmp_path):
    storage = ImageStorage(Path(tmp_path))
    image = UploadFile(filename="virus.exe", file=BytesIO(b"bad"), headers={"content-type": "application/x-msdownload"})
    with pytest.raises(ValueError, match="unsupported_image_type"):
        await storage.save_evidence_image(image)


def test_user_schema_requires_email_for_otp():
    with pytest.raises(ValueError):
        UserCreate(full_name="No Email", password="StrongPass123")


@pytest.mark.asyncio
async def test_http_error_has_api_envelope():
    class State:
        request_id = None

    class Request:
        state = State()
        url = type("URL", (), {"path": "/test"})()
        method = "GET"

    response = await handle_http_exception(Request(), HTTPException(status_code=404, detail="item_not_found"))
    assert response.status_code == 404
    assert response.body.startswith(b"{")


@pytest.mark.asyncio
async def test_unexpected_error_hides_internal_message():
    class State:
        request_id = None

    class Request:
        state = State()
        url = type("URL", (), {"path": "/test"})()
        method = "GET"

    response = await handle_unexpected_exception(Request(), RuntimeError("database password"))
    assert response.status_code == 500
    assert b"database password" not in response.body
