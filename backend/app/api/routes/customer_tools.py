from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models.appointment_db import AppointmentModel
from app.database.models.customer_tools_db import (
    MaintenanceReminderModel,
    SupportRequestModel,
)
from app.database.models.service_log_db import ServiceLogModel
from app.database.models.vehicle_db import VehicleModel
from app.database.models.user_db import UserModel
from app.database.session import get_session
from app.api.dependencies import (
    ensure_store_access,
    get_current_user,
    require_admin,
)
from app.schemas.customer_tools_schema import (
    InvoiceResponse,
    MaintenanceReminderCreate,
    MaintenanceReminderResponse,
    SupportRequestCreate,
    SupportRequestReply,
    SupportRequestResponse,
)

router = APIRouter(tags=["Customer Tools"])


@router.get(
    "/support-requests",
    response_model=List[SupportRequestResponse],
)
async def list_all_support_requests(
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    result = await session.exec(
        select(SupportRequestModel).order_by(SupportRequestModel.created_at.desc())
    )
    return result.all()



@router.get(
    "/maintenance-reminders/user/{user_id}",
    response_model=List[MaintenanceReminderResponse],
)
async def list_maintenance_reminders(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    result = await session.exec(
        select(MaintenanceReminderModel)
        .where(MaintenanceReminderModel.owner_id == user_id)
        .order_by(MaintenanceReminderModel.due_date)
    )
    return result.all()


@router.post(
    "/maintenance-reminders",
    response_model=MaintenanceReminderResponse,
    status_code=201,
)
async def create_maintenance_reminder(
    data: MaintenanceReminderCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != data.owner_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    vehicle = await session.get(VehicleModel, data.vehicle_id)
    if not vehicle or vehicle.owner_id != data.owner_id:
        raise HTTPException(status_code=404, detail="vehicle_not_found")
    reminder = MaintenanceReminderModel(**data.model_dump())
    session.add(reminder)
    await session.commit()
    await session.refresh(reminder)
    return reminder


@router.patch(
    "/maintenance-reminders/{reminder_id}/complete",
    response_model=MaintenanceReminderResponse,
)
async def complete_maintenance_reminder(
    reminder_id: UUID,
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    reminder = await session.get(MaintenanceReminderModel, reminder_id)
    if not reminder or reminder.owner_id != user_id:
        raise HTTPException(status_code=404, detail="reminder_not_found")
    reminder.is_completed = True
    await session.commit()
    await session.refresh(reminder)
    return reminder


@router.get(
    "/support-requests/user/{user_id}",
    response_model=List[SupportRequestResponse],
)
async def list_support_requests(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    result = await session.exec(
        select(SupportRequestModel)
        .where(SupportRequestModel.owner_id == user_id)
        .order_by(SupportRequestModel.created_at.desc())
    )
    return result.all()


@router.post(
    "/support-requests",
    response_model=SupportRequestResponse,
    status_code=201,
)
async def create_support_request(
    data: SupportRequestCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != data.owner_id:
        raise HTTPException(status_code=403, detail="owner_access_required")
    request = SupportRequestModel(**data.model_dump())
    session.add(request)
    await session.commit()
    await session.refresh(request)
    return request


@router.patch(
    "/support-requests/{request_id}",
    response_model=SupportRequestResponse,
)
async def reply_to_support_request(
    request_id: UUID,
    data: SupportRequestReply,
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    request = await session.get(SupportRequestModel, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="support_request_not_found")
    request.status = data.status
    request.response = data.response
    await session.commit()
    await session.refresh(request)
    return request


@router.delete("/support-requests/{request_id}")
async def delete_support_request(
    request_id: UUID,
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_admin),
):
    request = await session.get(SupportRequestModel, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="support_request_not_found")
    await session.delete(request)
    await session.commit()
    return {"detail": "deleted"}


@router.get(
    "/invoices/appointment/{appointment_id}",
    response_model=InvoiceResponse,
)
async def get_appointment_invoice(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    appointment = await session.get(AppointmentModel, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="appointment_not_found")
    if appointment.customer_id != current_user.id:
        if current_user.role.lower() == "admin":
            pass
        elif current_user.role.lower() in {"staff", "store_manager"}:
            ensure_store_access(current_user, appointment.store_id)
        else:
            raise HTTPException(status_code=403, detail="owner_access_required")
    if appointment.current_status != "COMPLETED":
        raise HTTPException(status_code=404, detail="invoice_not_available")
    result = await session.exec(
        select(ServiceLogModel).where(
            ServiceLogModel.appointment_id == appointment_id
        )
    )
    service_log = result.first()
    if not service_log:
        raise HTTPException(status_code=404, detail="invoice_not_available")
    return InvoiceResponse(
        invoice_number=service_log.id,
        appointment_id=appointment_id,
        total_amount=service_log.total_amount,
        issued_at=service_log.completed_at,
    )
