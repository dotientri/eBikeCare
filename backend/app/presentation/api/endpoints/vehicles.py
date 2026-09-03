from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.vehicle_repo import VehicleRepository
from app.use_cases.vehicle_use_case import VehicleUseCase
from app.presentation.schemas.vehicle_schema import VehicleCreate, VehicleResponse

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])

def get_vehicle_use_case(session: AsyncSession = Depends(get_session)) -> VehicleUseCase:
    repo = VehicleRepository(session)
    return VehicleUseCase(repo)

@router.post("/", response_model=VehicleResponse)
async def register_vehicle(
    data: VehicleCreate,
    use_case: VehicleUseCase = Depends(get_vehicle_use_case)
):
    try:
        return await use_case.register_vehicle(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/owner/{owner_id}", response_model=List[VehicleResponse])
async def get_customer_vehicles(
    owner_id: UUID,
    use_case: VehicleUseCase = Depends(get_vehicle_use_case)
):
    return await use_case.get_customer_vehicles(owner_id)