from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import (
    ensure_appointment_access,
    ensure_store_access,
    get_current_user,
    require_admin,
    require_support_staff,
)
from app.database.models.appointment_db import AppointmentModel
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.part_db import PartModel
from app.database.models.service_detail_db import ServiceDetailModel
from app.database.models.service_log_db import ServiceLogModel
from app.database.models.store_db import StoreModel
from app.database.models.user_db import UserModel
from app.database.models.vehicle_db import VehicleModel
from app.database.session import get_session
from app.repositories.service_log_repo import ServiceLogRepository
from app.schemas.service_log_schema import (
    ServiceLogCreate,
    ServiceLogAmountUpdate,
    ServiceLogResponse,
)
from app.services.service_log_service import ServiceLogService

router = APIRouter(prefix="/service-logs", tags=["Service Logs"])


async def _response_for_log(session: AsyncSession, log):
    appointment = await session.get(AppointmentModel, log.appointment_id)
    customer = await session.get(UserModel, appointment.customer_id) if appointment else None
    vehicle = await session.get(VehicleModel, appointment.vehicle_id) if appointment else None
    store = await session.get(StoreModel, appointment.store_id) if appointment else None
    completed_by = await session.get(UserModel, log.completed_by) if log.completed_by else None
    result = await session.exec(
        select(ServiceDetailModel, PartModel.part_name)
        .join(PartModel, PartModel.id == ServiceDetailModel.part_id)
        .where(ServiceDetailModel.service_log_id == log.id)
    )
    details = [
        {
            "id": detail.id,
            "service_log_id": detail.service_log_id,
            "part_id": detail.part_id,
            "part_name": part_name,
            "quantity": detail.quantity,
            "price_applied": detail.price_applied,
        }
        for detail, part_name in result.all()
    ]
    return {
        "id": log.id,
        "appointment_id": log.appointment_id,
        "total_amount": log.total_amount,
        "completed_at": log.completed_at,
        "completed_by": log.completed_by,
        "completed_by_name": completed_by.full_name if completed_by else None,
        "diagnosis": log.diagnosis,
        "work_performed": log.work_performed,
        "service_type": appointment.service_type if appointment else None,
        "appointment_notes": appointment.notes if appointment else None,
        "customer_name": customer.full_name if customer else None,
        "vehicle_name": " ".join(
            value for value in (vehicle.vehicle_brand, vehicle.vehicle_model) if value
        ) if vehicle else None,
        "frame_number": vehicle.frame_number if vehicle else None,
        "odometer_km": appointment.odometer_km if appointment else None,
        "store_name": store.store_name if store else None,
        "details": details,
    }


def get_service_log_service(
    session: AsyncSession = Depends(get_session),
) -> ServiceLogService:
    return ServiceLogService(ServiceLogRepository(session))

@router.patch("/{service_log_id}/amount", response_model=ServiceLogResponse)
async def update_service_log_amount(
    service_log_id: UUID,
    data: ServiceLogAmountUpdate,
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    log = await session.get(ServiceLogModel, service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    log.total_amount = data.total_amount
    await session.commit()
    await session.refresh(log)
    return await _response_for_log(session, log)


@router.get("/", response_model=List[ServiceLogResponse])
async def get_all_service_logs(
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    _: UserModel = Depends(require_admin),
):
    logs = await service.get_all_logs()
    return [await _response_for_log(session, log) for log in logs]


@router.get("/appointment/{appointment_id}", response_model=ServiceLogResponse)
async def get_service_log_by_appointment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(get_current_user),
):
    await ensure_appointment_access(session, current_user, appointment_id)
    log = await service.get_logs_by_appointment(appointment_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    db_log = await session.get(ServiceLogModel, log.id)
    return await _response_for_log(session, db_log)


@router.get("/store/{store_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_store(
    store_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(get_current_user),
):
    ensure_store_access(current_user, store_id)
    logs = await service.get_logs_by_store(store_id)
    return [await _response_for_log(session, log) for log in logs]


@router.get("/user/{user_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id and current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")
    logs = await service.get_logs_by_user(user_id)
    return [await _response_for_log(session, log) for log in logs]


@router.get("/vehicle/{vehicle_id}", response_model=List[ServiceLogResponse])
async def get_service_logs_by_vehicle(
    vehicle_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(get_current_user),
):
    from app.database.models.vehicle_db import VehicleModel

    vehicle = await session.get(VehicleModel, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    if vehicle.owner_id != current_user.id and current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")
    logs = await service.get_logs_by_vehicle(vehicle_id)
    return [await _response_for_log(session, log) for log in logs]


@router.get("/{service_log_id}", response_model=ServiceLogResponse)
async def get_service_log_by_id(
    service_log_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(get_current_user),
):
    log = await service.get_log_by_id(service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    await ensure_appointment_access(session, current_user, log.appointment_id)
    db_log = await session.get(ServiceLogModel, log.id)
    return await _response_for_log(session, db_log)


@router.post("/", response_model=ServiceLogResponse)
async def create_service_log(
    data: ServiceLogCreate,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(require_support_staff),
):
    await ensure_appointment_access(session, current_user, data.appointment_id)
    log = await service.create_service_record(data, current_user.id)
    db_log = await session.get(ServiceLogModel, log.id)
    return await _response_for_log(session, db_log)


@router.put("/{service_log_id}", response_model=ServiceLogResponse)
async def update_service_log(
    service_log_id: UUID,
    data: ServiceLogCreate,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(require_support_staff),
):
    log = await service.get_log_by_id(service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    await ensure_appointment_access(session, current_user, log.appointment_id)
    await ensure_appointment_access(session, current_user, data.appointment_id)
    log.appointment_id = data.appointment_id
    log.total_amount = data.total_amount
    log.diagnosis = data.diagnosis
    log.work_performed = data.work_performed
    details = [
        {
            "part_id": item.part_id,
            "quantity": item.quantity,
            "price_applied": item.price_applied,
        }
        for item in data.details
    ]
    updated = await service.update_service_record(log, details)
    db_log = await session.get(ServiceLogModel, updated.id)
    return await _response_for_log(session, db_log)


@router.delete("/{service_log_id}")
async def delete_service_log(
    service_log_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: ServiceLogService = Depends(get_service_log_service),
    current_user: UserModel = Depends(require_support_staff),
):
    log = await service.get_log_by_id(service_log_id)
    if not log:
        raise HTTPException(status_code=404, detail="service_log_not_found")
    await ensure_appointment_access(session, current_user, log.appointment_id)
    db_log = await session.get(ServiceLogModel, service_log_id)
    if db_log:
        await session.exec(
            delete(InvoicePaymentModel).where(
                InvoicePaymentModel.invoice_id == service_log_id
            )
        )
        await session.exec(
            delete(ServiceDetailModel).where(
                ServiceDetailModel.service_log_id == service_log_id
            )
        )
        await session.delete(db_log)
        await session.commit()
    return {"detail": "deleted"}
