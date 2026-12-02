from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.api.dependencies import (
    ensure_appointment_access,
    ensure_store_access,
    require_admin,
    require_support_staff,
)
from app.api.routes.users import register_user
from app.database.models.user_db import UserModel
from app.models.user_role import UserRole
from app.schemas.user_schema import UserCreate


def _user(role: str, store_id=None) -> UserModel:
    return UserModel(
        id=uuid4(),
        full_name="Test User",
        password_hash="not-a-real-password",
        role=role,
        store_id=store_id,
    )


@pytest.mark.parametrize("role", ["staff", "store_manager"])
def test_staff_roles_are_limited_to_assigned_store(role):
    assigned_store = uuid4()
    user = _user(role, assigned_store)

    ensure_store_access(user, assigned_store)
    with pytest.raises(HTTPException) as error:
        ensure_store_access(user, uuid4())

    assert error.value.status_code == 403


def test_admin_can_access_any_store():
    ensure_store_access(_user("admin"), uuid4())


def test_customer_cannot_access_a_store_workspace():
    with pytest.raises(HTTPException) as error:
        ensure_store_access(_user("user"), uuid4())

    assert error.value.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize("role", ["admin", "staff", "store_manager"])
async def test_support_staff_roles_can_access_support_queue(role):
    assert await require_support_staff(_user(role))


@pytest.mark.asyncio
async def test_customer_cannot_access_support_queue():
    with pytest.raises(HTTPException) as error:
        await require_support_staff(_user("user"))

    assert error.value.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize("role", ["admin", "staff", "store_manager", "user"])
async def test_each_role_can_access_its_own_appointment_scope(role):
    store_id = uuid4()
    customer_id = uuid4()
    user = _user(role, store_id if role in {"staff", "store_manager"} else None)
    if role == "user":
        user.id = customer_id
    appointment = type(
        "Appointment",
        (),
        {"store_id": store_id, "customer_id": customer_id},
    )()

    class FakeSession:
        async def get(self, _model, _appointment_id):
            return appointment

    assert await ensure_appointment_access(FakeSession(), user, uuid4()) is appointment


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("role", "expected_detail"),
    [
        ("staff", "assigned_store_required"),
        ("store_manager", "assigned_store_required"),
        ("user", "owner_access_required"),
    ],
)
async def test_roles_cannot_access_another_users_or_stores_appointment(
    role, expected_detail
):
    appointment = type(
        "Appointment",
        (),
        {"store_id": uuid4(), "customer_id": uuid4()},
    )()

    class FakeSession:
        async def get(self, _model, _appointment_id):
            return appointment

    with pytest.raises(HTTPException) as error:
        await ensure_appointment_access(FakeSession(), _user(role), uuid4())

    assert error.value.status_code == 403
    assert error.value.detail == expected_detail


@pytest.mark.asyncio
async def test_non_admin_cannot_pass_admin_guard():
    with pytest.raises(HTTPException) as error:
        await require_admin(_user("staff"))

    assert error.value.status_code == 403


@pytest.mark.asyncio
async def test_public_registration_ignores_requested_privileged_role():
    class FakeUserService:
        created_user = None

        async def register_user(self, data):
            self.created_user = data
            return data

    service = FakeUserService()
    data = UserCreate(
        full_name="New Customer",
        email="customer@example.com",
        password="StrongPass123",
        role=UserRole.ADMIN,
        store_id=uuid4(),
    )

    result = await register_user(data, service)

    assert result.role == UserRole.USER
    assert result.store_id is None
    assert service.created_user.role == UserRole.USER
    assert service.created_user.store_id is None
