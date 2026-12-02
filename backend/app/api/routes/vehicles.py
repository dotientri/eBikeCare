from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from app.database.session import get_session
from app.database.models.user_db import UserModel
from app.database.models.appointment_db import AppointmentModel
from app.api.dependencies import get_current_user, require_admin
from app.repositories.vehicle_repo import VehicleRepository
from app.services.vehicle_service import VehicleService
from app.schemas.vehicle_schema import (
    VehicleCreate,
    VehicleOdometerUpdate,
    VehicleResponse,
)

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


def _ensure_vehicle_access(user: UserModel, owner_id: UUID) -> None:
    if user.id != owner_id and user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")


def get_vehicle_service(session: AsyncSession = Depends(get_session)) -> VehicleService:
    repo = VehicleRepository(session)
    return VehicleService(repo)


@router.get("/", response_model=List[VehicleResponse])
async def get_all_vehicles(
    service: VehicleService = Depends(get_vehicle_service),
    _: UserModel = Depends(require_admin),
):
    return await service.get_all_vehicles()


@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle_by_id(
    vehicle_id: UUID,
    service: VehicleService = Depends(get_vehicle_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    vehicle = await service.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    if current_user.id != vehicle.owner_id and current_user.role.lower() != "admin":
        if current_user.role.lower() not in {"staff", "store_manager"}:
            raise HTTPException(status_code=403, detail="owner_access_required")
        result = await session.exec(
            select(AppointmentModel.id).where(
                AppointmentModel.vehicle_id == vehicle_id,
                AppointmentModel.store_id == current_user.store_id,
            )
        )
        if result.first() is None:
            raise HTTPException(status_code=403, detail="assigned_store_required")
    return vehicle


@router.get("/frame/{frame_number}", response_model=VehicleResponse)
async def get_vehicle_by_frame_number(
    frame_number: str,
    service: VehicleService = Depends(get_vehicle_service),
    _: UserModel = Depends(require_admin),
):
    vehicle = await service.get_vehicle_by_frame_number(frame_number)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    return vehicle

@router.post("/", response_model=VehicleResponse)
async def register_vehicle(
    data: VehicleCreate,
    service: VehicleService = Depends(get_vehicle_service),
    current_user: UserModel = Depends(get_current_user),
):
    if data.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    try:
        return await service.register_vehicle(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: UUID,
    data: VehicleCreate,
    service: VehicleService = Depends(get_vehicle_service),
    current_user: UserModel = Depends(get_current_user),
):
    vehicle = await service.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    _ensure_vehicle_access(current_user, vehicle.owner_id)
    if data.owner_id != vehicle.owner_id:
        raise HTTPException(status_code=400, detail="vehicle_owner_cannot_be_changed")
    vehicle.owner_id = data.owner_id
    vehicle.frame_number = data.frame_number
    vehicle.vehicle_brand = data.vehicle_brand
    vehicle.vehicle_model = data.vehicle_model
    vehicle.photo_url = data.photo_url
    vehicle.battery_health = data.battery_health
    return await service.update_vehicle(vehicle)

@router.patch("/{vehicle_id}/odometer", response_model=VehicleResponse)
async def update_vehicle_odometer(
    vehicle_id: UUID,
    data: VehicleOdometerUpdate,
    service: VehicleService = Depends(get_vehicle_service),
    current_user: UserModel = Depends(get_current_user),
):
    vehicle = await service.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    _ensure_vehicle_access(current_user, vehicle.owner_id)
    return await service.update_odometer(str(vehicle_id), data.odometer_km)


@router.delete("/{vehicle_id}")
async def delete_vehicle(
    vehicle_id: UUID,
    service: VehicleService = Depends(get_vehicle_service),
    current_user: UserModel = Depends(get_current_user),
):
    vehicle = await service.get_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    _ensure_vehicle_access(current_user, vehicle.owner_id)
    await service.delete_vehicle(vehicle_id)
    return {"detail": "deleted"}

@router.get("/owner/{owner_id}", response_model=List[VehicleResponse])
async def get_customer_vehicles(
    owner_id: UUID,
    service: VehicleService = Depends(get_vehicle_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_vehicle_access(current_user, owner_id)
    return await service.get_customer_vehicles(owner_id)