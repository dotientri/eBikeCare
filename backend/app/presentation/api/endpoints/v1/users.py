from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.user_repo import UserRepository
from app.use_cases.user_use_case import UserUseCase
from app.presentation.schemas.user_schema import LoginRequest, OTPVerify, TokenResponse, UserCreate, UserResponse
from app.domain.models.user_role import UserRole
from app.infrastructure.email_service import send_email_otp

router = APIRouter(prefix="/users", tags=["Users"])

def get_user_use_case(session: AsyncSession = Depends(get_session)) -> UserUseCase:
    repo = UserRepository(session)
    return UserUseCase(repo, otp_sender=send_email_otp)


@router.get("/", response_model=List[UserResponse])
async def get_all_users(use_case: UserUseCase = Depends(get_user_use_case)):
    return await use_case.get_all_users()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(user_id: UUID, use_case: UserUseCase = Depends(get_user_use_case)):
    user = await use_case.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.get("/search", response_model=List[UserResponse])
async def get_users_by_name(first_name: str, last_name: str, use_case: UserUseCase = Depends(get_user_use_case)):
    return await use_case.get_users_by_name(first_name, last_name)


@router.get("/email/{email}", response_model=UserResponse)
async def get_user_by_email(email: str, use_case: UserUseCase = Depends(get_user_use_case)):
    user = await use_case.get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.get("/phone/{phone_number}", response_model=UserResponse)
async def get_user_by_phone_number(phone_number: str, use_case: UserUseCase = Depends(get_user_use_case)):
    user = await use_case.get_user_by_phone_number(phone_number)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


@router.get("/store/{store_id}", response_model=List[UserResponse])
async def get_users_by_store(store_id: UUID, use_case: UserUseCase = Depends(get_user_use_case)):
    return await use_case.get_users_by_store(store_id)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: UUID, data: UserCreate, use_case: UserUseCase = Depends(get_user_use_case)):
    user = await use_case.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    user.full_name = data.full_name
    user.phone_number = data.phone_number
    user.email = str(data.email).lower() if data.email else None
    user.role = data.role
    user.store_id = data.store_id
    return await use_case.update_user(user)


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_role(user_id: UUID, new_role: UserRole, use_case: UserUseCase = Depends(get_user_use_case)):
    user = await use_case.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return await use_case.update_role(user_id, new_role)


@router.delete("/{user_id}")
async def delete_user(user_id: UUID, use_case: UserUseCase = Depends(get_user_use_case)):
    await use_case.delete_user(user_id)
    return {"detail": "deleted"}

@router.post("/register", response_model=UserResponse)
async def register_user(
    data: UserCreate,
    use_case: UserUseCase = Depends(get_user_use_case)
):
    try:
        return await use_case.register_user(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/verify-otp", response_model=UserResponse)
async def verify_otp(data: OTPVerify, use_case: UserUseCase = Depends(get_user_use_case)):
    try:
        return await use_case.verify_otp(data.identifier, data.otp)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, use_case: UserUseCase = Depends(get_user_use_case)):
    try:
        return TokenResponse(access_token=await use_case.login(data))
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))