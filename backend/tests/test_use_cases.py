from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.domain.models.appointment import Appointment
from app.domain.models.appointment_status import AppointmentStatus
from app.domain.models.part import Part
from app.domain.models.store import Store
from app.domain.models.store_inventory import StoreInventory
from app.domain.models.store_status import StoreStatus
from app.domain.models.user import User
from app.domain.models.user_role import UserRole
from app.domain.models.vehicle import Vehicle
from app.presentation.schemas.user_schema import LoginRequest, UserCreate
from app.presentation.schemas.vehicle_schema import VehicleCreate
from app.presentation.schemas.appointment_schema import AppointmentCreate
from app.use_cases.part_use_case import PartUseCase
from app.use_cases.store_inventory_use_case import StoreInventoryUseCase
from app.use_cases.store_use_case import StoreUseCase
from app.use_cases.user_use_case import UserUseCase
from app.use_cases.vehicle_use_case import VehicleUseCase


class FakeStoreRepo:
    async def get_all_stores(self):
        return [Store(id=uuid4(), store_name="S1", store_address="A", store_phone_number="1", store_status=StoreStatus.OPEN, latitude=0.0, longitude=0.0, created_at=datetime.now(timezone.utc))]

    async def get_stores_by_status(self, store_status):
        if store_status == StoreStatus.OPEN:
            return [Store(id=uuid4(), store_name="S1", store_address="A", store_phone_number="1", store_status=StoreStatus.OPEN, latitude=0.0, longitude=0.0, created_at=datetime.now(timezone.utc))]
        return []


class FakeVehicleRepo:
    def __init__(self):
        self.saved = None

    async def get_vehicle_by_frame_number(self, frame_number):
        return None

    async def create_vehicle(self, vehicle):
        self.saved = vehicle
        return vehicle

    async def get_vehicles_by_owner_id(self, owner_id):
        return []


class FakeUserRepo:
    async def get_user_by_email(self, email):
        return None

    async def get_user_by_phone_number(self, phone_number):
        return None

    async def create_user(self, user):
        return user

    async def update_user(self, user):
        return user


class FakeInventoryRepo:
    async def get_by_store_and_part(self, store_id, part_id):
        return StoreInventory(inventory_id=uuid4(), store_id=store_id, part_id=part_id, stock_quantity=10, last_updated=datetime.now(timezone.utc))

    async def update_store_inventory(self, store_id, part_id, stock_quantity):
        return StoreInventory(inventory_id=uuid4(), store_id=store_id, part_id=part_id, stock_quantity=stock_quantity, last_updated=datetime.now(timezone.utc))


@pytest.mark.asyncio
async def test_store_use_case_get_active_stores():
    use_case = StoreUseCase(FakeStoreRepo())
    stores = await use_case.get_active_stores()
    assert len(stores) == 1


@pytest.mark.asyncio
async def test_vehicle_use_case_register_vehicle():
    repo = FakeVehicleRepo()
    use_case = VehicleUseCase(repo)
    vehicle = await use_case.register_vehicle(
        VehicleCreate(
            owner_id=uuid4(),
            frame_number="ABCD123",
            vehicle_model="Tesla Model 3",
            photo_url="https://images.unsplash.com/photo-ev-sample",
            battery_health=90,
        )
    )
    assert vehicle.frame_number == "ABCD123"
    assert repo.saved is vehicle


@pytest.mark.asyncio
async def test_inventory_use_case_consume_part():
    use_case = StoreInventoryUseCase(FakeInventoryRepo())
    inventory = await use_case.consume_part(uuid4(), uuid4(), 3)
    assert inventory.stock_quantity == 7


@pytest.mark.asyncio
async def test_user_use_case_register_user():
    user_repo = FakeUserRepo()
    use_case = UserUseCase(user_repo)
    user = await use_case.register_user(
        UserCreate(
            full_name="Nguyen Van A",
            email="a@example.com",
            phone_number="0909090909",
            password="StrongPass123",
            role=UserRole.USER,
            store_id=None,
        )
    )
    assert user.email == "a@example.com"
    assert user.password_hash != "StrongPass123"


@pytest.mark.asyncio
async def test_part_use_case_get_all_parts():
    parts = [Part(part_id=uuid4(), part_name="Battery", base_price=100.0, created_at=datetime.now(timezone.utc))]

    class FakePartRepo:
        async def get_all_parts(self):
            return parts

    use_case = PartUseCase(FakePartRepo())
    assert await use_case.get_all_parts() == parts
