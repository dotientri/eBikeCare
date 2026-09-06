from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.appointment_repo import AppointmentRepository
from app.use_cases.appointment_use_case import AppointmentUseCase
from app.presentation.schemas.appointment_schema import AppointmentCreate, AppointmentResponse
from app.domain.models.appointment_status import AppointmentStatus

router = APIRouter(prefix="/appointments", tags=["Appointments"])

def get_appointment_use_case(session: AsyncSession = Depends(get_session)) -> AppointmentUseCase:
    repo = AppointmentRepository(session)
    return AppointmentUseCase(repo)


@router.get("/user/{user_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_user_id(user_id: UUID, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    return await use_case.get_appointments_by_user_id(user_id)


@router.get("/store/{store_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_store_id(store_id: UUID, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    return await use_case.get_appointments_by_store_id(store_id)


@router.get("/vehicle/{vehicle_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_vehicle_id(vehicle_id: UUID, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    return await use_case.get_appointments_by_vehicle_id(vehicle_id)


@router.get("/store/{store_id}/status/{status}", response_model=List[AppointmentResponse])
async def get_appointments_by_status_and_store(store_id: UUID, status: AppointmentStatus, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    return await use_case.get_appointments_by_status_and_store(status, store_id)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment_by_id(appointment_id: UUID, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    appointment = await use_case.get_appointment_by_id(appointment_id)
    if not appointment:
        raise ValueError("appointment_not_found")
    return appointment

@router.post("/{customer_id}", response_model=AppointmentResponse)
async def schedule_appointment(
    customer_id: UUID,
    data: AppointmentCreate,
    use_case: AppointmentUseCase = Depends(get_appointment_use_case)
):
    return await use_case.schedule_appointment(customer_id, data)

@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
async def update_status(
    appointment_id: UUID,
    status: AppointmentStatus,
    use_case: AppointmentUseCase = Depends(get_appointment_use_case)
):
    return await use_case.update_status(appointment_id, status)


@router.delete("/{appointment_id}")
async def delete_appointment(appointment_id: UUID, use_case: AppointmentUseCase = Depends(get_appointment_use_case)):
    await use_case.delete_appointment(appointment_id)
    return {"detail": "deleted"}