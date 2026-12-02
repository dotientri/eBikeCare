from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pwdlib import PasswordHash
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import (
    ensure_store_access,
    get_current_user,
    require_admin,
)
from app.database.models.user_db import UserModel
from app.database.models.store_db import StoreModel
from app.database.session import get_session
from app.models.user_role import UserRole
from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import (
    LoginRequest,
    MagicLinkResendRequest,
    MagicLinkVerify,
    TokenResponse,
    UserAssignmentUpdate,
    UserAdminUpdate,
    UserProfileUpdate,
    PasswordChange,
    UserCreate,
    UserResponse,
)
from app.services.email_service import send_email_magic_link
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])
_password_hash = PasswordHash.recommended()


def get_user_service(session: AsyncSession = Depends(get_session)) -> UserService:
    return UserService(
        UserRepository(session),
        magic_link_sender=send_email_magic_link,
    )


@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    service: UserService = Depends(get_user_service),
    _: UserModel = Depends(require_admin),
):
    return await service.get_all_users()


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: UserModel = Depends(get_current_user),
):
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_current_user_profile(
    data: UserProfileUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if data.phone_number and data.phone_number != current_user.phone_number:
        existing = await session.exec(
            select(UserModel.id).where(
                UserModel.phone_number == data.phone_number,
                UserModel.id != current_user.id,
            )
        )
        if existing.first() is not None:
            raise HTTPException(status_code=409, detail="phone_number_already_exists")
    current_user.full_name = data.full_name
    current_user.phone_number = data.phone_number
    session.add(current_user)
    await session.commit()
    await session.refresh(current_user)
    return current_user


@router.post("/me/change-password")
async def change_current_user_password(
    data: PasswordChange,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if not _password_hash.verify(data.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="current_password_incorrect")
    if data.current_password == data.new_password:
        raise HTTPException(status_code=400, detail="new_password_must_be_different")
    current_user.password_hash = _password_hash.hash(data.new_password)
    session.add(current_user)
    await session.commit()
    return {"detail": "password_changed"}


@router.get("/search", response_model=List[UserResponse])
async def get_users_by_name(
    first_name: str,
    last_name: str,
    service: UserService = Depends(get_user_service),
    _: UserModel = Depends(require_admin),
):
    return await service.get_users_by_name(first_name, last_name)


@router.get("/email/{email}", response_model=UserResponse)
async def get_user_by_email(
    email: str,
    service: UserService = Depends(get_user_service),
    _: UserModel = Depends(require_admin),
):
    user = await service.get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.get("/phone/{phone_number}", response_model=UserResponse)
async def get_user_by_phone_number(
    phone_number: str,
    service: UserService = Depends(get_user_service),
    _: UserModel = Depends(require_admin),
):
    user = await service.get_user_by_phone_number(phone_number)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.get("/store/{store_id}", response_model=List[UserResponse])
async def get_users_by_store(
    store_id: UUID,
    service: UserService = Depends(get_user_service),
    current_user: UserModel = Depends(get_current_user),
):
    ensure_store_access(current_user, store_id)
    return await service.get_users_by_store(store_id)


@router.post("/", response_model=UserResponse, status_code=201)
async def create_user_by_admin(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    if data.role in {UserRole.STAFF, UserRole.STORE_MANAGER}:
        if data.store_id is None or not await session.get(StoreModel, data.store_id):
            raise HTTPException(
                status_code=400,
                detail="valid_store_required_for_staff_role",
            )
    elif data.store_id is not None:
        raise HTTPException(status_code=400, detail="store_not_allowed_for_role")
    try:
        return await service.create_admin_user(data)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id and current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.patch("/{user_id}/management", response_model=UserResponse)
async def update_user_management(
    user_id: UUID,
    data: UserAdminUpdate,
    service: UserService = Depends(get_user_service),
    session: AsyncSession = Depends(get_session),
    current_admin: UserModel = Depends(require_admin),
):
    if user_id == current_admin.id and data.role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="cannot_change_own_admin_role")
    if data.store_id is not None and not await session.get(StoreModel, data.store_id):
        raise HTTPException(status_code=404, detail="store_not_found")
    email = str(data.email).lower()
    existing_email = await session.exec(
        select(UserModel.id).where(
            UserModel.email == email,
            UserModel.id != user_id,
        )
    )
    if existing_email.first() is not None:
        raise HTTPException(status_code=409, detail="email_already_exists")
    if data.phone_number:
        existing_phone = await session.exec(
            select(UserModel.id).where(
                UserModel.phone_number == data.phone_number,
                UserModel.id != user_id,
            )
        )
        if existing_phone.first() is not None:
            raise HTTPException(status_code=409, detail="phone_number_already_exists")
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    user.full_name = data.full_name.strip()
    user.email = email
    user.phone_number = data.phone_number
    user.role = data.role
    user.store_id = data.store_id
    return await service.update_user(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    data: UserCreate,
    service: UserService = Depends(get_user_service),
    session: AsyncSession = Depends(get_session),
    current_admin: UserModel = Depends(require_admin),
):
    if user_id == current_admin.id and data.role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="cannot_change_own_admin_role")
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    user.full_name = data.full_name
    user.phone_number = data.phone_number
    user.email = str(data.email).lower() if data.email else None
    user.role = data.role
    if data.role in {UserRole.STAFF, UserRole.STORE_MANAGER}:
        if data.store_id is None:
            raise HTTPException(
                status_code=400,
                detail="store_required_for_staff_role",
            )
        if not await session.get(StoreModel, data.store_id):
            raise HTTPException(status_code=404, detail="store_not_found")
        user.store_id = data.store_id
    else:
        user.store_id = None
    return await service.update_user(user)


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_role(
    user_id: UUID,
    new_role: UserRole,
    service: UserService = Depends(get_user_service),
    current_admin: UserModel = Depends(require_admin),
):
    if user_id == current_admin.id and new_role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="cannot_change_own_admin_role")
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    if new_role in {UserRole.STAFF, UserRole.STORE_MANAGER} and not user.store_id:
        raise HTTPException(
            status_code=400,
            detail="assign_store_before_adding_staff_role",
        )
    user.role = new_role
    if new_role not in {UserRole.STAFF, UserRole.STORE_MANAGER}:
        user.store_id = None
    return await service.update_user(user)


@router.patch("/{user_id}/assignment", response_model=UserResponse)
async def update_user_assignment(
    user_id: UUID,
    data: UserAssignmentUpdate,
    service: UserService = Depends(get_user_service),
    session: AsyncSession = Depends(get_session),
    current_admin: UserModel = Depends(require_admin),
):
    if user_id == current_admin.id and data.role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="cannot_change_own_admin_role")
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")

    if data.role in {UserRole.STAFF, UserRole.STORE_MANAGER}:
        if data.store_id is None:
            raise HTTPException(
                status_code=400,
                detail="store_required_for_staff_role",
            )
        if not await session.get(StoreModel, data.store_id):
            raise HTTPException(status_code=404, detail="store_not_found")
        user.store_id = data.store_id
    else:
        user.store_id = None

    user.role = data.role
    return await service.update_user(user)


@router.delete("/{user_id}")
async def delete_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    current_admin: UserModel = Depends(require_admin),
):
    if user_id == current_admin.id:
        raise HTTPException(status_code=400, detail="cannot_delete_own_admin_account")
    await service.delete_user(user_id)
    return {"detail": "deleted"}


@router.post("/register", response_model=UserResponse)
async def register_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
):
    try:
        public_user = data.model_copy(
            update={"role": UserRole.USER, "store_id": None}
        )
        return await service.register_user(public_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/verify-magic-link", response_model=UserResponse)
async def verify_magic_link(
    data: MagicLinkVerify,
    service: UserService = Depends(get_user_service),
):
    try:
        return await service.verify_magic_link(data.token)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/resend-magic-link")
async def resend_magic_link(
    data: MagicLinkResendRequest,
    service: UserService = Depends(get_user_service),
):
    await service.resend_magic_link(str(data.email))
    return {"detail": "if_account_requires_verification_check_email"}


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    service: UserService = Depends(get_user_service),
):
    try:
        return TokenResponse(access_token=await service.login(data))
    except ValueError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error
