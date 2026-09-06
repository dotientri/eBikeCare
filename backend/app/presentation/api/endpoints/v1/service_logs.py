from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.service_log_repo import ServiceLogRepository
from app.presentation.schemas.service_log_schema import ServiceDetailCreate, ServiceLogCreate, ServiceLogResponse
from app.use_cases.service_log_use_case import ServiceLogUseCase

router = APIRouter(prefix="/service-logs", tags=["Service Logs"])


def get_service_log_use_case(session: AsyncSession = Depends(get_session)) -> ServiceLogUseCase:
    return ServiceLogUseCase(ServiceLogRepository(session))


@router.get("/", response_model=List[ServiceLogResponse])
async def get_all_service_logs(use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    return await use_case.get_all_logs()


@router.get("/{service_log_id}", response_model=ServiceLogResponse)
async def get_service_log_by_id(service_log_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    log = await use_case.get_log_by_id(service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    return log


@router.get("/appointment/{appointment_id}", response_model=ServiceLogResponse)
async def get_service_log_by_appointment(appointment_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    log = await use_case.get_logs_by_appointment(appointment_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    return log


@router.get("/store/{store_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_store(store_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    return await use_case.get_logs_by_store(store_id)


@router.get("/user/{user_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_user(user_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    return await use_case.get_logs_by_user(user_id)


@router.get("/vehicle/{vehicle_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_vehicle(vehicle_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    return await use_case.get_logs_by_vehicle(vehicle_id)


@router.post("/", response_model=ServiceLogResponse)
async def create_service_log(data: ServiceLogCreate, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    return await use_case.create_service_record(data)


@router.put("/{service_log_id}", response_model=ServiceLogResponse)
async def update_service_log(service_log_id: UUID, data: ServiceLogCreate, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    log = await use_case.get_log_by_id(service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    log.appointment_id = data.appointment_id
    log.total_amount = data.total_amount
    details = [
        {"part_id": item.part_id, "quantity": item.quantity, "price_applied": item.price_applied}
        for item in data.details
    ]
    return await use_case.update_service_record(log, details)


@router.delete("/{service_log_id}")
async def delete_service_log(service_log_id: UUID, use_case: ServiceLogUseCase = Depends(get_service_log_use_case)):
    await use_case.delete_service_record(service_log_id)
    return {"detail": "deleted"}
