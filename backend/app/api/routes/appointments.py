from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List
from uuid import UUID
from app.database.session import get_session
from app.database.models.appointment_db import AppointmentModel
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.repair_evidence_db import RepairEvidenceModel
from app.database.models.user_db import UserModel
from app.database.models.vehicle_db import VehicleModel
from app.database.models.store_db import StoreModel
from app.database.models.service_log_db import ServiceLogModel
from app.database.models.service_detail_db import ServiceDetailModel
from app.api.dependencies import (
    ensure_store_access,
    get_current_user,
    require_admin,
    require_support_staff,
)
from app.repositories.appointment_repo import AppointmentRepository
from app.services.appointment_service import AppointmentService
from app.schemas.appointment_schema import (
    AdminAppointmentCreate,
    AppointmentAdminUpdate,
    AppointmentCreate,
    AppointmentResponse,
    QuoteDecision,
    QuoteUpdate,
    ServiceCompletionCreate,
)
from app.schemas.customer_tools_schema import InvoiceResponse
from app.services.inventory_consumption import consume_service_parts
from app.models.appointment_status import AppointmentStatus

router = APIRouter(prefix="/appointments", tags=["Appointments"])


def _ensure_store_access(user: UserModel, store_id: UUID) -> None:
    ensure_store_access(user, store_id)


def get_appointment_service(session: AsyncSession = Depends(get_session)) -> AppointmentService:
    repo = AppointmentRepository(session)
    return AppointmentService(repo)


@router.get("/user/{user_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_user_id(
    user_id: UUID,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id and current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")
    return await service.get_appointments_by_user_id(user_id)


@router.get("/store/{store_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_store_id(
    store_id: UUID,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_store_access(current_user, store_id)
    return await service.get_appointments_by_store_id(store_id)

@router.post("/admin", response_model=AppointmentResponse, status_code=201)
async def admin_schedule_appointment(
    data: AdminAppointmentCreate,
    service: AppointmentService = Depends(get_appointment_service),
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    customer = await session.get(UserModel, data.customer_id)
    if not customer or customer.role.lower() != "user":
        raise HTTPException(status_code=404, detail="customer_not_found")
    vehicle = await session.get(VehicleModel, data.vehicle_id)
    if not vehicle or vehicle.owner_id != customer.id:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    store = await session.get(StoreModel, data.store_id)
    if not store or store.status != "OPEN":
        raise HTTPException(status_code=404, detail="open_store_not_found")
    if (
        vehicle.vehicle_brand != "Chưa xác định"
        and store.brand.casefold() != "đa hãng"
        and vehicle.vehicle_brand.casefold() != store.brand.casefold()
    ):
        raise HTTPException(status_code=400, detail="store_brand_mismatch")
    appointment_data = AppointmentCreate(
        **data.model_dump(exclude={"customer_id"})
    )
    return await service.schedule_appointment(customer.id, appointment_data)


@router.get("/vehicle/{vehicle_id}", response_model=List[AppointmentResponse])
async def get_appointments_by_vehicle_id(
    vehicle_id: UUID,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    appointments = await service.get_appointments_by_vehicle_id(vehicle_id)
    role = current_user.role.lower()
    if role == "admin":
        return appointments
    if role in {"staff", "store_manager"}:
        for appointment in appointments:
            _ensure_store_access(current_user, appointment.store_id)
    elif any(appointment.customer_id != current_user.id for appointment in appointments):
        raise HTTPException(status_code=403, detail="owner_access_required")
    return appointments


@router.get("/store/{store_id}/status/{status}", response_model=List[AppointmentResponse])
async def get_appointments_by_status_and_store(
    store_id: UUID,
    status: AppointmentStatus,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    _ensure_store_access(current_user, store_id)
    return await service.get_appointments_by_status_and_store(status, store_id)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment_by_id(
    appointment_id: UUID,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await service.get_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    if appointment.customer_id != current_user.id:
        _ensure_store_access(current_user, appointment.store_id)
    return appointment

@router.post("/{customer_id}", response_model=AppointmentResponse)
async def schedule_appointment(
    customer_id: UUID,
    data: AppointmentCreate,
    service: AppointmentService = Depends(get_appointment_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != customer_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    if current_user.role.lower() != "user":
        raise HTTPException(status_code=403, detail="customer_role_required")
    vehicle = await session.get(VehicleModel, data.vehicle_id)
    if not vehicle or vehicle.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    store = await session.get(StoreModel, data.store_id)
    if not store or store.status != "OPEN":
        raise HTTPException(status_code=404, detail="open_store_not_found")
    if (
        vehicle.vehicle_brand != "Chưa xác định"
        and store.brand.casefold() != "đa hãng"
        and vehicle.vehicle_brand.casefold() != store.brand.casefold()
    ):
        raise HTTPException(status_code=400, detail="store_brand_mismatch")
    return await service.schedule_appointment(customer_id, data)

@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
async def update_status(
    appointment_id: UUID,
    status: AppointmentStatus,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await service.get_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    _ensure_store_access(current_user, appointment.store_id)
    try:
        return await service.update_status(appointment_id, status)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def admin_update_appointment(
    appointment_id: UUID,
    data: AppointmentAdminUpdate,
    service: AppointmentService = Depends(get_appointment_service),
    _: UserModel = Depends(require_admin),
):
    try:
        return await service.update_schedule(appointment_id, data)
    except ValueError as error:
        status_code = 404 if str(error) == "appointment_not_found" else 409
        raise HTTPException(status_code=status_code, detail=str(error)) from error

@router.put("/{appointment_id}/quote", response_model=AppointmentResponse)
async def set_quote(
    appointment_id: UUID,
    data: QuoteUpdate,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await service.get_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    _ensure_store_access(current_user, appointment.store_id)
    return await service.set_quote(appointment_id, data.amount, data.notes)


@router.post("/{appointment_id}/quote/decision", response_model=AppointmentResponse)
async def decide_quote(
    appointment_id: UUID,
    data: QuoteDecision,
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await service.get_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    if appointment.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    return await service.decide_quote(appointment_id, data.approved)


@router.post("/{appointment_id}/complete", response_model=InvoiceResponse)
async def complete_service(
    appointment_id: UUID,
    data: ServiceCompletionCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await session.get(AppointmentModel, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    _ensure_store_access(current_user, appointment.store_id)
    if appointment.current_status != AppointmentStatus.IN_PROGRESS:
        raise HTTPException(status_code=409, detail="appointment_not_in_progress")
    if appointment.quote_status == "PENDING":
        raise HTTPException(status_code=409, detail="quote_requires_customer_approval")
    if (
        appointment.quote_status == "APPROVED"
        and appointment.quote_amount is not None
        and data.total_amount > appointment.quote_amount
    ):
        raise HTTPException(
            status_code=409,
            detail="final_amount_exceeds_approved_quote",
        )

    existing_log = await session.exec(
        select(ServiceLogModel).where(
            ServiceLogModel.appointment_id == appointment_id
        )
    )
    if existing_log.first():
        raise HTTPException(status_code=409, detail="invoice_already_exists")

    service_log = ServiceLogModel(
        appointment_id=appointment_id,
        total_amount=data.total_amount,
        completed_by=current_user.id,
        diagnosis=data.diagnosis,
        work_performed=data.work_performed,
    )
    try:
        await consume_service_parts(session, appointment.store_id, data.details)
        session.add(service_log)
        if data.details:
            await session.flush()
            session.add_all(
                [
                    ServiceDetailModel(
                        service_log_id=service_log.id,
                        part_id=detail.part_id,
                        quantity=detail.quantity,
                        price_applied=detail.price_applied,
                    )
                    for detail in data.details
                ]
            )
        appointment.current_status = AppointmentStatus.COMPLETED
        session.add(appointment)
        await session.commit()
    except ValueError as error:
        await session.rollback()
        raise HTTPException(status_code=409, detail=str(error)) from error
    await session.refresh(service_log)
    return InvoiceResponse(
        invoice_number=service_log.id,
        appointment_id=appointment_id,
        total_amount=service_log.total_amount,
        issued_at=service_log.completed_at,
    )


@router.delete("/{appointment_id}")
async def delete_appointment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: AppointmentService = Depends(get_appointment_service),
    current_user: UserModel = Depends(require_support_staff),
):
    appointment = await service.get_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    _ensure_store_access(current_user, appointment.store_id)
    log_result = await session.exec(
        select(ServiceLogModel).where(
            ServiceLogModel.appointment_id == appointment_id
        )
    )
    log = log_result.first()
    if log:
        await session.exec(
            delete(InvoicePaymentModel).where(
                InvoicePaymentModel.appointment_id == appointment_id
            )
        )
        await session.exec(
            delete(ServiceDetailModel).where(
                ServiceDetailModel.service_log_id == log.id
            )
        )
        await session.delete(log)
    await session.exec(
        delete(RepairEvidenceModel).where(
            RepairEvidenceModel.appointment_id == appointment_id
        )
    )
    appointment_model = await session.get(AppointmentModel, appointment_id)
    if appointment_model:
        await session.delete(appointment_model)
    await session.commit()
    return {"detail": "deleted"}