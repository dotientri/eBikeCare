from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func, or_
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import get_current_user
from app.database.models.appointment_db import AppointmentModel
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.service_log_db import ServiceLogModel
from app.database.models.store_db import StoreModel
from app.database.models.user_db import UserModel
from app.database.session import get_session

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/revenue")
async def get_revenue_summary(
    session: AsyncSession = Depends(get_session),
    current_user: UserModel = Depends(get_current_user),
):
    role = current_user.role.lower()
    if role not in {"admin", "store_manager"}:
        raise HTTPException(status_code=403, detail="manager_or_admin_required")
    if role == "store_manager" and current_user.store_id is None:
        raise HTTPException(status_code=403, detail="assigned_store_required")

    completed_revenue = (
        select(
            AppointmentModel.store_id.label("store_id"),
            func.sum(ServiceLogModel.total_amount).label("billed"),
            func.sum(
                case(
                    (
                        InvoicePaymentModel.payment_status == "PAID",
                        InvoicePaymentModel.amount,
                    ),
                    else_=0,
                )
            ).label("collected"),
            func.sum(
                case(
                    (
                        or_(
                            InvoicePaymentModel.id.is_(None),
                            InvoicePaymentModel.payment_status != "PAID",
                        ),
                        ServiceLogModel.total_amount,
                    ),
                    else_=0,
                )
            ).label("outstanding"),
        )
        .join(
            ServiceLogModel,
            ServiceLogModel.appointment_id == AppointmentModel.id,
        )
        .outerjoin(
            InvoicePaymentModel,
            InvoicePaymentModel.invoice_id == ServiceLogModel.id,
        )
        .where(AppointmentModel.current_status == "COMPLETED")
        .group_by(AppointmentModel.store_id)
        .subquery()
    )

    query = (
        select(
            StoreModel.id,
            StoreModel.store_name,
            func.coalesce(completed_revenue.c.billed, 0).label("billed"),
            func.coalesce(completed_revenue.c.collected, 0).label("collected"),
            func.coalesce(completed_revenue.c.outstanding, 0).label("outstanding"),
        )
        .outerjoin(completed_revenue, completed_revenue.c.store_id == StoreModel.id)
        .order_by(StoreModel.store_name)
    )
    if role == "store_manager":
        query = query.where(StoreModel.id == current_user.store_id)

    rows = (await session.exec(query)).all()
    stores = [
        {
            "store_id": str(row[0]),
            "store_name": row[1],
            "billed_revenue": float(row[2] or 0),
            "collected_revenue": float(row[3] or 0),
            "outstanding_amount": float(row[4] or 0),
        }
        for row in rows
    ]
    return {
        "billed_revenue": sum(row["billed_revenue"] for row in stores),
        "collected_revenue": sum(row["collected_revenue"] for row in stores),
        "outstanding_amount": sum(row["outstanding_amount"] for row in stores),
        "stores": stores,
    }
