from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.user_repo import UserRepository
from app.use_cases.user_use_case import UserUseCase
from app.presentation.schemas.user_schema import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])

def get_user_use_case(session: AsyncSession = Depends(get_session)) -> UserUseCase:
    repo = UserRepository(session)
    return UserUseCase(repo)

@router.post("/register", response_model=UserResponse)
async def register_user(
    data: UserCreate,
    use_case: UserUseCase = Depends(get_user_use_case)
):
    try:
        return await use_case.register_user(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))