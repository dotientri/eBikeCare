"""Idempotently add local demo records. Run with `python -m scripts.seed_demo_data`."""

import asyncio
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from pwdlib import PasswordHash
from sqlalchemy import func, text
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models import (
    appointment_db,
    part_db,
    repair_evidence_db,
    service_detail_db,
    service_log_db,
    store_db,
    store_inventory_db,
    vehicle_db,
)
from app.database.models.customer_tools_db import (
    MaintenanceReminderModel,
    SupportRequestModel,
)
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.database.models.part_review_db import PartReviewModel
from app.database.models.user_db import SQLModel, UserModel
from app.database.session import engine
from app.core.demo_accounts import DEMO_ACCOUNTS
from app.core.demo_branches import DEMO_BRANCHES, demo_branch_ids


MINIMUM_ROWS = 20
SEED_NAMESPACE = uuid5(NAMESPACE_URL, "ebikecare-local-demo-data-v1")
SAMPLE_PARTS = (
    ("Má phanh trước xe điện", 180_000, 120_000),
    ("Má phanh sau xe điện", 190_000, 120_000),
    ("Lốp trước xe điện", 720_000, 150_000),
    ("Lốp sau xe điện", 890_000, 180_000),
    ("Ruột lốp xe điện", 120_000, 100_000),
    ("Dây phanh xe điện", 95_000, 100_000),
    ("Đèn pha LED", 450_000, 120_000),
    ("Đèn hậu LED", 260_000, 100_000),
    ("Gương chiếu hậu", 50_000, 50_000),
    ("Tay ga xe điện", 520_000, 150_000),
    ("Bộ sạc pin xe điện 1800W", 5_000_000, 100_000),
    ("Pin xe điện", 15_000_000, 250_000),
    ("Bộ điều khiển động cơ", 2_500_000, 200_000),
    ("Cảm biến tốc độ", 350_000, 120_000),
    ("Dây điện động cơ", 420_000, 180_000),
    ("Ổ khóa điện", 310_000, 120_000),
    ("Chân chống xe điện", 240_000, 100_000),
    ("Bạc đạn bánh trước", 160_000, 150_000),
    ("Bạc đạn bánh sau", 190_000, 180_000),
    ("Công tắc phanh", 130_000, 100_000),
)
def _id(table: str, index: int) -> UUID:
    return uuid5(SEED_NAMESPACE, f"{table}-{index:02d}")


async def _add_missing(session: AsyncSession, model, records: list) -> None:
    ids = [record.id for record in records]
    existing_ids = set(
        (
            await session.exec(
                select(model.id).where(model.id.in_(ids))
            )
        ).all()
    )
    session.add_all(record for record in records if record.id not in existing_ids)
    await session.flush()


async def _upsert_seed_records(session: AsyncSession, model, records: list) -> None:
    ids = [record.id for record in records]
    existing_records = (
        await session.exec(select(model).where(model.id.in_(ids)))
    ).all()
    existing_by_id = {record.id: record for record in existing_records}
    for record in records:
        existing = existing_by_id.get(record.id)
        if existing is None:
            session.add(record)
            continue
        for field in model.model_fields:
            if field != "id":
                setattr(existing, field, getattr(record, field))
    await session.flush()


async def _ensure_hcm_stores(session: AsyncSession) -> list[UUID]:
    branch_ids = demo_branch_ids()
    query = select(store_db.StoreModel).where(
        store_db.StoreModel.id.in_(branch_ids)
    )
    stores = list((await session.exec(query)).all())
    if len(stores) < len(DEMO_BRANCHES):
        await _add_missing(
            session,
            store_db.StoreModel,
            [
                store_db.StoreModel(**branch, created_at=datetime.now(timezone.utc))
                for branch in DEMO_BRANCHES
            ],
        )
    return [branch["id"] for branch in DEMO_BRANCHES]


async def _ensure_demo_users(
    session: AsyncSession,
    store_ids: list[UUID],
) -> dict[str, UserModel]:
    emails = [email for email, _, _, _ in DEMO_ACCOUNTS]
    existing = (
        await session.exec(select(UserModel).where(UserModel.email.in_(emails)))
    ).all()
    users = {user.email: user for user in existing if user.email}
    missing = [account for account in DEMO_ACCOUNTS if account[0] not in users]
    password = os.getenv("DEMO_ACCOUNT_PASSWORD", "")
    if missing and len(password) < 12:
        raise RuntimeError(
            "Set DEMO_ACCOUNT_PASSWORD (at least 12 characters) before seeding demo users."
        )
    password_hash = PasswordHash.recommended().hash(password) if missing else None
    for email, name, role, branch_index in DEMO_ACCOUNTS:
        store_id = store_ids[branch_index] if branch_index is not None else None
        user = users.get(email)
        if user is None:
            user = UserModel(
                id=uuid5(SEED_NAMESPACE, f"account-{email}"),
                full_name=name,
                email=email,
                password_hash=password_hash,
                role=role,
                is_active=True,
                store_id=store_id,
                is_verified=True,
                created_at=datetime.now(timezone.utc),
            )
            session.add(user)
            users[email] = user
        else:
            user.role = role
            user.store_id = store_id
    await session.flush()
    return users


async def seed_demo_data() -> dict[str, int]:
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
        await connection.execute(
            text(
                "ALTER TABLE parts ADD COLUMN IF NOT EXISTS "
                "price_is_estimate BOOLEAN NOT NULL DEFAULT false"
            )
        )
        await connection.execute(
            text(
                "ALTER TABLE parts ADD COLUMN IF NOT EXISTS price_checked_at TIMESTAMPTZ"
            )
        )
        await connection.execute(
            text("ALTER TABLE parts ADD COLUMN IF NOT EXISTS image_url VARCHAR(1000)")
        )

    async with AsyncSession(engine, expire_on_commit=False) as session:
        from main import seed_datbike_parts

        await seed_datbike_parts(session)
        store_ids = await _ensure_hcm_stores(session)
        demo_users = await _ensure_demo_users(session, store_ids)
        customer = demo_users["demo.user@evcare.test"]
        staff_users = [
            demo_users[f"demo.staff{index:02d}@evcare.test"]
            for index in range(1, 11)
        ]
        now = datetime.now(timezone.utc)

        vehicles = [
            vehicle_db.VehicleModel(
                id=_id("vehicles", index),
                owner_id=customer.id,
                frame_number=f"SEED-DEMO-{index + 1:04d}",
                vehicle_brand="Dat Bike",
                vehicle_model=("Quantum S" if index % 2 == 0 else "Weaver++"),
                battery_health=95 - index % 6,
                purchase_date=date.today() - timedelta(days=365 + index),
                warranty_expiry=date.today() + timedelta(days=365 - index),
                odometer_km=1_000 + index * 250,
                created_at=now,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _add_missing(session, vehicle_db.VehicleModel, vehicles)

        parts = [
            part_db.PartModel(
                id=_id("parts", index),
                brand="Phụ tùng phổ thông (ước tính)",
                part_name=name,
                base_price=float(price),
                source_url=None,
                price_is_estimate=True,
                price_checked_at=None,
                created_at=now,
            )
            for index, (name, price, _) in enumerate(SAMPLE_PARTS)
        ]
        await _upsert_seed_records(session, part_db.PartModel, parts)
        service_totals = [price + labor for _, price, labor in SAMPLE_PARTS]

        existing_customer_reviews = (
            await session.exec(
                select(PartReviewModel.part_id).where(
                    PartReviewModel.user_id == customer.id,
                    PartReviewModel.part_id.in_([part.id for part in parts]),
                )
            )
        ).all()
        reviewed_part_ids = set(existing_customer_reviews)
        reviews = [
            PartReviewModel(
                id=_id("part_reviews", index),
                part_id=part.id,
                user_id=customer.id,
                rating=4 + index % 2,
                comment=(
                    "Đánh giá mẫu kiểm thử: phụ tùng phù hợp và thông tin sản phẩm "
                    "dễ theo dõi."
                ),
                created_at=now - timedelta(days=index),
                updated_at=now - timedelta(days=index),
            )
            for index, part in enumerate(parts)
            if part.id not in reviewed_part_ids
        ]
        await _add_missing(session, PartReviewModel, reviews)

        appointments = [
            appointment_db.AppointmentModel(
                id=_id("appointments", index),
                customer_id=customer.id,
                store_id=store_ids[index % len(store_ids)],
                vehicle_id=vehicles[index].id,
                schedule_time=now - timedelta(days=index + 1),
                current_status="COMPLETED",
                notes="Dữ liệu mẫu để kiểm thử quy trình bảo dưỡng.",
                service_type="Bảo dưỡng định kỳ",
                odometer_km=1_000 + index * 250,
                quote_amount=service_totals[index],
                quote_notes=(
                    f"Phụ tùng {SAMPLE_PARTS[index][1]:,.0f}đ; "
                    f"công {SAMPLE_PARTS[index][2]:,.0f}đ. "
                    "Giá phụ tùng là mức tham khảo."
                ),
                quote_status="APPROVED",
                created_at=now,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _upsert_seed_records(
            session, appointment_db.AppointmentModel, appointments
        )

        service_logs = [
            service_log_db.ServiceLogModel(
                id=_id("services_log", index),
                appointment_id=appointments[index].id,
                total_amount=service_totals[index],
                completed_at=now - timedelta(days=index),
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _upsert_seed_records(session, service_log_db.ServiceLogModel, service_logs)

        service_details = [
            service_detail_db.ServiceDetailModel(
                id=_id("service_details", index),
                service_log_id=service_logs[index].id,
                part_id=parts[index].id,
                quantity=1,
                price_applied=parts[index].base_price or 0,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _upsert_seed_records(
            session, service_detail_db.ServiceDetailModel, service_details
        )

        evidences = [
            repair_evidence_db.RepairEvidenceModel(
                id=_id("repair_evidences", index),
                appointment_id=appointments[index].id,
                part_name=SAMPLE_PARTS[index][0],
                photo_url=f"https://example.invalid/demo-repair-{index + 1:02d}.jpg",
                uploaded_by=staff_users[index % len(staff_users)].id,
                uploaded_at=now - timedelta(days=index),
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _add_missing(
            session, repair_evidence_db.RepairEvidenceModel, evidences
        )

        existing_inventory = (
            await session.exec(
                select(store_inventory_db.StoreInventoryModel).where(
                    store_inventory_db.StoreInventoryModel.store_id.in_(store_ids),
                    store_inventory_db.StoreInventoryModel.part_id.in_(
                        [part.id for part in parts]
                    ),
                )
            )
        ).all()
        existing_inventory_pairs = {
            (item.store_id, item.part_id) for item in existing_inventory
        }
        inventory = [
            store_inventory_db.StoreInventoryModel(
                id=uuid5(
                    SEED_NAMESPACE,
                    f"store-inventory-{store_id}-{part.id}",
                ),
                store_id=store_id,
                part_id=part.id,
                stock_quantity=5 + (store_index + part_index) % 16,
                last_updated=now,
            )
            for store_index, store_id in enumerate(store_ids)
            for part_index, part in enumerate(parts)
            if (store_id, part.id) not in existing_inventory_pairs
        ]
        await _add_missing(
            session, store_inventory_db.StoreInventoryModel, inventory
        )

        payments = [
            InvoicePaymentModel(
                id=_id("invoice_payments", index),
                appointment_id=appointments[index].id,
                invoice_id=service_logs[index].id,
                amount=service_totals[index],
                payment_method="CASH",
                payment_status="UNPAID",
                created_at=now,
                paid_at=None,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _upsert_seed_records(session, InvoicePaymentModel, payments)

        reminders = [
            MaintenanceReminderModel(
                id=_id("maintenance_reminders", index),
                owner_id=customer.id,
                vehicle_id=vehicles[index].id,
                title=f"Kiểm tra định kỳ lần {index + 1:02d}",
                due_date=date.today() + timedelta(days=30 + index),
                due_odometer_km=2_000 + index * 250,
                created_at=now,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _add_missing(session, MaintenanceReminderModel, reminders)

        support_requests = [
            SupportRequestModel(
                id=_id("support_requests", index),
                owner_id=customer.id,
                subject=f"Yêu cầu hỗ trợ mẫu {index + 1:02d}",
                message="Dữ liệu mẫu để kiểm thử chức năng hỗ trợ khách hàng.",
                status="OPEN",
                created_at=now,
            )
            for index in range(MINIMUM_ROWS)
        ]
        await _add_missing(session, SupportRequestModel, support_requests)

        await session.commit()

        counts = {}
        for table in SQLModel.metadata.sorted_tables:
            count = (
                await session.exec(select(func.count()).select_from(table))
            ).one()
            counts[table.name] = count
            minimum = len(DEMO_BRANCHES) if table.name == "stores" else MINIMUM_ROWS
            minimum = len(DEMO_ACCOUNTS) if table.name == "users" else minimum
            if count < minimum:
                raise RuntimeError(
                    f"Table {table.name} has {count} rows; expected at least {minimum}."
                )
        seeded_part_ids = [part.id for part in parts]
        for store_id in store_ids:
            inventory_count = (
                await session.exec(
                    select(func.count())
                    .select_from(store_inventory_db.StoreInventoryModel)
                    .where(
                        store_inventory_db.StoreInventoryModel.store_id == store_id,
                        store_inventory_db.StoreInventoryModel.part_id.in_(
                            seeded_part_ids
                        ),
                    )
                )
            ).one()
            if inventory_count < MINIMUM_ROWS:
                raise RuntimeError(
                    f"Store {store_id} has {inventory_count} seeded inventory rows; "
                    f"expected at least {MINIMUM_ROWS}."
                )
        return counts


async def main() -> None:
    counts = await seed_demo_data()
    for table, count in counts.items():
        print(f"{table}: {count} rows")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
