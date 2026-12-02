import pytest
from fastapi import HTTPException
from uuid import uuid4

from app.api.routes.users import (
    _password_hash,
    change_current_user_password,
    update_current_user_profile,
)
from app.database.models.user_db import UserModel
from app.schemas.user_schema import PasswordChange, UserProfileUpdate


class _Session:
    def __init__(self):
        self.committed = False

    def add(self, _record):
        pass

    async def commit(self):
        self.committed = True

    async def refresh(self, _record):
        pass

    async def exec(self, _statement):
        return _Result()


class _Result:
    def first(self):
        return None


def _user():
    return UserModel(
        id=uuid4(),
        full_name="Test Customer",
        email="customer@example.com",
        password_hash=_password_hash.hash("old-password-123"),
        role="user",
    )


@pytest.mark.asyncio
async def test_profile_update_changes_only_user_profile_fields():
    user = _user()
    session = _Session()

    updated = await update_current_user_profile(
        UserProfileUpdate(full_name="  Updated Name  ", phone_number="0912345678"),
        session,
        user,
    )

    assert updated.full_name == "Updated Name"
    assert updated.phone_number == "0912345678"
    assert session.committed


@pytest.mark.asyncio
async def test_password_change_checks_current_password_and_hashes_new_password():
    user = _user()
    session = _Session()

    with pytest.raises(HTTPException) as error:
        await change_current_user_password(
            PasswordChange(
                current_password="wrong-password",
                new_password="new-password-123",
            ),
            session,
            user,
        )
    assert error.value.status_code == 400
    assert not session.committed

    await change_current_user_password(
        PasswordChange(
            current_password="old-password-123",
            new_password="new-password-123",
        ),
        session,
        user,
    )
    assert _password_hash.verify("new-password-123", user.password_hash)
    assert session.committed


def test_profile_validation_rejects_blank_names_and_invalid_phone_numbers():
    with pytest.raises(ValueError):
        UserProfileUpdate(full_name=" ", phone_number=None)
    with pytest.raises(ValueError):
        UserProfileUpdate(full_name="Valid Name", phone_number="not-a-phone")
