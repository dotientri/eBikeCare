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


@router.get("/", response_model=List[VehicleResponse])
async def get_all_vehicles(use_case: VehicleUseCase = Depends(get_vehicle_use_case)):
    return await use_case.get_all_vehicles()


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle_by_id(vehicle_id: UUID, use_case: VehicleUseCase = Depends(get_vehicle_use_case)):
    vehicle = await use_case.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    return vehicle


@router.get("/frame/{frame_number}", response_model=VehicleResponse)
async def get_vehicle_by_frame_number(frame_number: str, use_case: VehicleUseCase = Depends(get_vehicle_use_case)):
    vehicle = await use_case.get_vehicle_by_frame_number(frame_number)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    return vehicle

@router.post("/", response_model=VehicleResponse)
async def register_vehicle(
    data: VehicleCreate,
    use_case: VehicleUseCase = Depends(get_vehicle_use_case)
):
    try:
        return await use_case.register_vehicle(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(vehicle_id: UUID, data: VehicleCreate, use_case: VehicleUseCase = Depends(get_vehicle_use_case)):
    vehicle = await use_case.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    vehicle.owner_id = data.owner_id
    vehicle.frame_number = data.frame_number
    vehicle.vehicle_model = data.vehicle_model
    vehicle.photo_url = data.photo_url
    vehicle.battery_health = data.battery_health
    return await use_case.update_vehicle(vehicle)


@router.delete("/{vehicle_id}")
async def delete_vehicle(vehicle_id: UUID, use_case: VehicleUseCase = Depends(get_vehicle_use_case)):
    await use_case.delete_vehicle(vehicle_id)
    return {"detail": "deleted"}

@router.get("/owner/{owner_id}", response_model=List[VehicleResponse])
async def get_customer_vehicles(
    owner_id: UUID,
    use_case: VehicleUseCase = Depends(get_vehicle_use_case)
):
    return await use_case.get_customer_vehicles(owner_id)