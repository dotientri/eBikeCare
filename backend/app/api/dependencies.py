from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import JWT_ALGORITHM, JWT_SECRET
from app.database.models.user_db import UserModel
from app.database.session import get_session
from app.database.models.appointment_db import AppointmentModel

_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    session: AsyncSession = Depends(get_session),
) -> UserModel:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="authentication_required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        claims = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        user_id = UUID(claims["sub"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid_access_token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    user = await session.get(UserModel, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="inactive_or_unknown_user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def require_support_staff(
    user: UserModel = Depends(get_current_user),
) -> UserModel:
    if user.role.lower() not in {"admin", "staff", "store_manager"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="support_staff_required",
        )
    return user


async def require_admin(
    user: UserModel = Depends(get_current_user),
) -> UserModel:
    if user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="admin_required",
        )
    return user


def ensure_store_access(user: UserModel, store_id: UUID) -> None:
    role = user.role.lower()
    if role == "admin":
        return
    if role in {"staff", "store_manager"} and user.store_id == store_id:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="assigned_store_required",
    )


async def ensure_appointment_access(
    session: AsyncSession,
    user: UserModel,
    appointment_id: UUID,
) -> AppointmentModel:
    appointment = await session.get(AppointmentModel, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    if user.role.lower() == "admin":
        return appointment
    if user.role.lower() in {"staff", "store_manager"}:
        ensure_store_access(user, appointment.store_id)
    elif appointment.customer_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="owner_access_required",
        )
    return appointment
