from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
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