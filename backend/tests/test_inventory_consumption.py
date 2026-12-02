from uuid import uuid4

import pytest

from app.database.models.store_inventory_db import StoreInventoryModel
from app.schemas.appointment_schema import ServiceCompletionCreate, ServicePartUse
from app.services.inventory_consumption import consume_service_parts
from app.api.routes.store_inventory import _ensure_inventory_manager
from app.database.models.user_db import UserModel
from fastapi import HTTPException


class _Result:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows


class _Session:
    def __init__(self, inventory):
        self.inventory = inventory

    async def exec(self, _statement):
        return _Result(self.inventory)


@pytest.mark.asyncio
async def test_service_completion_decrements_only_the_assigned_store_stock():
    store_id = uuid4()
    part_id = uuid4()
    inventory = StoreInventoryModel(
        store_id=store_id,
        part_id=part_id,
        stock_quantity=4,
    )

    await consume_service_parts(
        _Session([inventory]),
        store_id,
        [ServicePartUse(part_id=part_id, quantity=3, price_applied=50000)],
    )

    assert inventory.stock_quantity == 1


@pytest.mark.asyncio
async def test_service_completion_rejects_insufficient_stock_without_mutating_it():
    store_id = uuid4()
    part_id = uuid4()
    inventory = StoreInventoryModel(
        store_id=store_id,
        part_id=part_id,
        stock_quantity=1,
    )

    with pytest.raises(ValueError, match="insufficient_stock"):
        await consume_service_parts(
            _Session([inventory]),
            store_id,
            [ServicePartUse(part_id=part_id, quantity=2, price_applied=50000)],
        )

    assert inventory.stock_quantity == 1


def test_service_completion_rejects_duplicate_part_lines():
    part_id = uuid4()
    with pytest.raises(ValueError, match="duplicate_service_part"):
        ServiceCompletionCreate(
            total_amount=100000,
            details=[
                {"part_id": part_id, "quantity": 1, "price_applied": 50000},
                {"part_id": part_id, "quantity": 1, "price_applied": 50000},
            ],
        )


def test_only_admins_and_store_managers_can_adjust_inventory():
    staff = UserModel(
        id=uuid4(),
        full_name="Store staff",
        password_hash="unused",
        role="staff",
        store_id=uuid4(),
    )
    manager = UserModel(
        id=uuid4(),
        full_name="Store manager",
        password_hash="unused",
        role="store_manager",
        store_id=uuid4(),
    )

    with pytest.raises(HTTPException) as error:
        _ensure_inventory_manager(staff)
    assert error.value.status_code == 403
    _ensure_inventory_manager(manager)
