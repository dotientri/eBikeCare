from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.models.appointment import Appointment
from app.models.appointment_status import AppointmentStatus
from app.models.part import Part
from app.models.store import Store
from app.models.store_inventory import StoreInventory
from app.models.store_status import StoreStatus
from app.models.user import User
from app.models.user_role import UserRole
from app.models.vehicle import Vehicle
from app.schemas.user_schema import LoginRequest, UserCreate
from app.schemas.vehicle_schema import VehicleCreate
from app.schemas.appointment_schema import AppointmentCreate
from app.services.part_service import PartService
from app.services.store_inventory_service import StoreInventoryService
from app.services.store_service import StoreService
from app.services.user_service import UserService
from app.services.vehicle_service import VehicleService


class FakeStoreRepo:
    def __init__(self):
        self.requested_city = None

    async def get_all_stores(self):
        return [Store(id=uuid4(), store_name="S1", store_address="A", store_phone_number="1", store_status=StoreStatus.OPEN, latitude=0.0, longitude=0.0, created_at=datetime.now(timezone.utc))]

    async def get_stores_by_status(self, store_status):
        if store_status == StoreStatus.OPEN:
            return [Store(id=uuid4(), store_name="S1", store_address="A", store_phone_number="1", store_status=StoreStatus.OPEN, latitude=0.0, longitude=0.0, created_at=datetime.now(timezone.utc))]
        return []

    async def get_stores_by_city(self, city):
        self.requested_city = city
        return await self.get_stores_by_status(StoreStatus.OPEN)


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
async def test_store_service_get_active_stores():
    service = StoreService(FakeStoreRepo())
    stores = await service.get_active_stores()
    assert len(stores) == 1


@pytest.mark.asyncio
async def test_store_service_filters_active_stores_by_city():
    repo = FakeStoreRepo()
    service = StoreService(repo)

    stores = await service.get_active_stores("Hồ Chí Minh")

    assert len(stores) == 1
    assert repo.requested_city == "Hồ Chí Minh"


@pytest.mark.asyncio
async def test_vehicle_service_register_vehicle():
    repo = FakeVehicleRepo()
    service = VehicleService(repo)
    vehicle = await service.register_vehicle(
        VehicleCreate(
            owner_id=uuid4(),
            frame_number="ABCD123",
            vehicle_brand="VinFast",
            vehicle_model="Feliz II",
            photo_url="https://images.unsplash.com/photo-ev-sample",
            battery_health=90,
        )
    )
    assert vehicle.frame_number == "ABCD123"
    assert vehicle.vehicle_brand == "VinFast"
    assert repo.saved is vehicle


@pytest.mark.asyncio
async def test_inventory_service_consume_part():
    service = StoreInventoryService(FakeInventoryRepo())
    inventory = await service.consume_part(uuid4(), uuid4(), 3)
    assert inventory.stock_quantity == 7


@pytest.mark.asyncio
async def test_user_service_register_user():
    user_repo = FakeUserRepo()
    service = UserService(user_repo)
    user = await service.register_user(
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
async def test_part_service_get_all_parts():
    parts = [Part(part_id=uuid4(), part_name="Battery", base_price=100.0, created_at=datetime.now(timezone.utc))]

    class FakePartRepo:
        async def get_all_parts(self):
            return parts

    service = PartService(FakePartRepo())
    assert await service.get_all_parts() == parts
