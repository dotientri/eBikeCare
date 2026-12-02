from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi import UploadFile

from app.models.appointment_status import AppointmentStatus
from app.models.appointment import Appointment
from app.models.part import Part
from app.models.store_inventory import StoreInventory
from app.models.store_status import StoreStatus
from app.models.user_role import UserRole
from app.services.file_storage import ImageStorage
from app.services import email_service
from app.api.response_handler import (
    handle_http_exception,
    handle_unexpected_exception,
    handle_validation_exception,
    wrap_successful_response,
)
from app.schemas.part_schema import PartCreate
from app.schemas.appointment_schema import AppointmentResponse
from app.schemas.store_inventory_schema import StoreInventoryResponse
from app.schemas.store_schema import StoreCreate
from app.schemas.user_schema import UserCreate
from app.schemas.vehicle_schema import VehicleCreate
from app.services.appointment_service import AppointmentService
from app.services.repair_evidence_service import RepairEvidenceService
from app.services.service_log_service import ServiceLogService
from app.services.store_inventory_service import StoreInventoryService
from app.services.user_service import UserService
from app.services.vehicle_service import VehicleService


class UserRepo:
    def __init__(self):
        self.users = {}
        self.updated = None

    async def get_user_by_email(self, email):
        return self.users.get(email.lower())

    async def get_user_by_phone_number(self, phone_number):
        return None

    async def get_user_by_id(self, user_id):
        return next((user for user in self.users.values() if user.id == user_id), None)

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


def test_appointment_response_maps_domain_id():
    appointment = Appointment(
        appointment_id=uuid4(),
        customer_id=uuid4(),
        store_id=uuid4(),
        vehicle_id=uuid4(),
        schedule_time=datetime.now(timezone.utc),
        current_status=AppointmentStatus.PENDING,
        notes=None,
        created_at=datetime.now(timezone.utc),
    )

    assert AppointmentResponse.model_validate(appointment).id == appointment.appointment_id


def test_inventory_response_maps_domain_id():
    inventory = StoreInventory(
        inventory_id=uuid4(),
        store_id=uuid4(),
        part_id=uuid4(),
        stock_quantity=3,
        last_updated=datetime.now(timezone.utc),
    )

    assert StoreInventoryResponse.model_validate(inventory).id == inventory.inventory_id


def test_store_schema_restricts_branches_to_ho_chi_minh_city():
    store = StoreCreate(
        store_name="EV Care · Quận 1",
        brand="Đa hãng",
        address="Khu vực Bến Thành, Quận 1, TP. Hồ Chí Minh (vị trí mẫu)",
        latitude=10.77,
        longitude=106.69,
    )
    assert store.brand == "Đa hãng"

    with pytest.raises(ValueError, match="store_must_be_in_ho_chi_minh_city"):
        StoreCreate(
            store_name="Out-of-city branch",
            address="Hà Nội",
            latitude=10.77,
            longitude=106.69,
        )


@pytest.mark.asyncio
async def test_register_user_sends_magic_link_and_hashes_password(monkeypatch):
    monkeypatch.setattr(
        "app.services.user_service.MAGIC_LINK_SECRET",
        "test-magic-link-secret-at-least-32-chars",
    )
    sent = []

    async def sender(email, token, expires):
        sent.append((email, token, expires))

    repo = UserRepo()
    user = await UserService(repo, magic_link_sender=sender).register_user(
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
    assert sent[0][1]
    assert sent[0][2] > 0


@pytest.mark.asyncio
async def test_verify_magic_link_marks_user_verified_and_is_one_time(monkeypatch):
    monkeypatch.setattr(
        "app.services.user_service.MAGIC_LINK_SECRET",
        "test-magic-link-secret-at-least-32-chars",
    )
    sent = []

    async def sender(email, token, expires):
        sent.append(token)

    repo = UserRepo()
    service = UserService(repo, magic_link_sender=sender)
    await service.register_user(
        UserCreate(full_name="Test User", email="test@example.com", password="StrongPass123")
    )
    verified = await service.verify_magic_link(sent[0])
    assert verified.is_verified is True
    assert repo.updated is verified
    with pytest.raises(ValueError, match="invalid_or_expired_magic_link"):
        await service.verify_magic_link(sent[0])


@pytest.mark.asyncio
async def test_verify_magic_link_rejects_invalid_token(monkeypatch):
    monkeypatch.setattr(
        "app.services.user_service.MAGIC_LINK_SECRET",
        "test-magic-link-secret-at-least-32-chars",
    )
    service = UserService(UserRepo())
    with pytest.raises(ValueError, match="invalid_or_expired_magic_link"):
        await service.verify_magic_link("not-a-token")


@pytest.mark.asyncio
async def test_resend_magic_link_only_sends_to_unverified_account(monkeypatch):
    monkeypatch.setattr(
        "app.services.user_service.MAGIC_LINK_SECRET",
        "test-magic-link-secret-at-least-32-chars",
    )
    sent = []

    async def sender(email, token, expires):
        sent.append((email, token, expires))

    repo = UserRepo()
    service = UserService(repo, magic_link_sender=sender)
    user = await service.register_user(
        UserCreate(full_name="Test User", email="test@example.com", password="StrongPass123")
    )
    await service.resend_magic_link("TEST@example.com")
    assert len(sent) == 2
    assert sent[1][0] == "test@example.com"

    user.is_verified = True
    await service.resend_magic_link("test@example.com")
    assert len(sent) == 2


@pytest.mark.asyncio
async def test_send_email_magic_link_uses_resend_api(monkeypatch):
    monkeypatch.setattr(email_service, "RESEND_API_KEY", "test-resend-key")
    monkeypatch.setattr(email_service, "RESEND_FROM_EMAIL", "verify@example.com")
    monkeypatch.setattr(
        email_service,
        "MAGIC_LINK_URL",
        "ebikecare://auth/verify",
    )
    captured = {}

    class Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return Response()

    monkeypatch.setattr(email_service, "urlopen", fake_urlopen)
    await email_service.send_email_magic_link(
        "user@example.com",
        "signed-token",
        900,
    )

    request = captured["request"]
    payload = json.loads(request.data)
    assert request.full_url == "https://api.resend.com/emails"
    assert request.get_header("Authorization") == "Bearer test-resend-key"
    assert captured["timeout"] == 15
    assert payload["from"] == "verify@example.com"
    assert payload["to"] == ["user@example.com"]
    assert "ebikecare://auth/verify?token=signed-token" in payload["html"]


@pytest.mark.asyncio
async def test_vehicle_registration_keeps_sample_photo_url():
    repo = VehicleRepo()
    vehicle = await VehicleService(repo).register_vehicle(
        VehicleCreate(
            owner_id=uuid4(),
            frame_number="FRAME-001",
            vehicle_model="Dat Bike Quantum S3",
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
        await VehicleService(DuplicateRepo()).register_vehicle(
            VehicleCreate(owner_id=uuid4(), frame_number="DUPLICATE", battery_health=80)
        )


@pytest.mark.asyncio
async def test_inventory_consume_rejects_insufficient_stock():
    repo = InventoryRepo(quantity=2)
    with pytest.raises(ValueError, match="Not_enough_stock"):
        await StoreInventoryService(repo).consume_part(uuid4(), uuid4(), 3)


@pytest.mark.asyncio
async def test_inventory_restock_rejects_negative_quantity():
    with pytest.raises(ValueError, match="quantity_must_be_positive"):
        await StoreInventoryService(InventoryRepo()).restock_part(uuid4(), uuid4(), -1)


@pytest.mark.asyncio
async def test_inventory_restock_updates_quantity():
    repo = InventoryRepo(quantity=2)
    result = await StoreInventoryService(repo).restock_part(uuid4(), uuid4(), 5)
    assert repo.updated_quantity == 7
    assert result.stock_quantity == 7


@pytest.mark.asyncio
async def test_schedule_appointment_defaults_to_pending():
    from app.schemas.appointment_schema import AppointmentCreate

    appointment = await AppointmentService(AppointmentRepo()).schedule_appointment(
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
    from app.schemas.service_log_schema import ServiceDetailCreate, ServiceLogCreate

    repo = ServiceRepo()
    await ServiceLogService(repo).create_service_record(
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
async def test_evidence_upload_service_creates_url():
    from app.schemas.repair_evidence_schema import RepairEvidenceCreate

    evidence = await RepairEvidenceService(EvidenceRepo()).upload_evidence(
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


def test_user_schema_requires_email_for_magic_link():
    with pytest.raises(ValueError):
        UserCreate(full_name="No Email", password="StrongPass123")


def test_unverified_part_price_must_be_marked_as_estimate():
    with pytest.raises(ValueError, match="published_price_requires_source_url"):
        PartCreate(part_name="Gương", base_price=50_000)

    estimate = PartCreate(
        part_name="Gương",
        base_price=50_000,
        price_is_estimate=True,
    )
    official = PartCreate(
        part_name="Gương Dat Bike",
        base_price=50_000,
        source_url="https://dat.bike/product/guong-chieu-hau-trai-07-ldth-03-18/",
    )

    assert estimate.price_is_estimate is True
    assert official.price_is_estimate is False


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
async def test_successful_api_response_has_success_envelope():
    class State:
        request_id = None

    class Request:
        state = State()
        url = type("URL", (), {"path": "/test"})()
        method = "GET"

    async def call_next(_request):
        from fastapi.responses import JSONResponse

        return JSONResponse({"items": ["ok"]})

    response = await wrap_successful_response(Request(), call_next)
    payload = json.loads(response.body)

    assert response.status_code == 200
    assert payload["success"] is True
    assert payload["data"] == {"items": ["ok"]}
    assert payload["error"] is None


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
