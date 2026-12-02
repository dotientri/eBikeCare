import json
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path
from sqlalchemy import text
from sqlmodel.ext.asyncio.session import AsyncSession
from uuid import NAMESPACE_URL, uuid5
from app.database.session import engine
from app.database.models.user_db import SQLModel
from app.database.models.user_db import UserModel
from app.database.models.part_review_db import PartReviewModel
from app.core.demo_branches import DEMO_BRANCHES
from app.api.routes import (
    appointments,
    customer_tools,
    parts,
    payments,
    reports,
    repair_evidences,
    service_logs,
    stores,
    store_inventory,
    users,
    vehicles,
)
from app.database.models import (
    store_db, vehicle_db, part_db, store_inventory_db, 
    appointment_db, repair_evidence_db, service_log_db, service_detail_db
)
from app.database.models.customer_tools_db import (
    MaintenanceReminderModel,
    SupportRequestModel,
)
from app.database.models.invoice_payment_db import InvoicePaymentModel
from app.api.response_handler import install_api_response_handling
from app.core.config import UPLOAD_DIR

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

OFFICIAL_ACCESSORY_IDS = {
    1819,
    1818,
    1421,
    1814,
    1801,
    1798,
    1419,
    1417,
}


async def ensure_user_table_columns() -> None:
    async with AsyncSession(engine) as session:
        email_exists = await session.execute(
            text("SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='email'")
        )
        if email_exists.first() is None:
            await session.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS email VARCHAR(254)"))
            await session.execute(
                text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email) WHERE email IS NOT NULL")
            )

        verified_exists = await session.execute(
            text("SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='is_verified'")
        )
        if verified_exists.first() is None:
            await session.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_verified BOOLEAN NOT NULL DEFAULT false"))

        await session.execute(
            text(
                """
                UPDATE users
                SET role = CASE
                    WHEN LOWER(role) IN ('customer', 'user') THEN 'user'
                    WHEN LOWER(role) IN ('manager', 'store_manager') THEN 'store_manager'
                    WHEN LOWER(role) = 'staff' THEN 'staff'
                    WHEN LOWER(role) = 'admin' THEN 'admin'
                    ELSE 'user'
                END
                WHERE role NOT IN ('user', 'staff', 'store_manager', 'admin')
                   OR role IS NULL
                """
            )
        )
        await session.commit()


async def ensure_vehicle_table_columns() -> None:
    async with AsyncSession(engine) as session:
        await session.execute(
            text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS vehicle_brand VARCHAR(80) NOT NULL DEFAULT 'Chưa xác định'")
        )
        await session.execute(
            text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS photo_url VARCHAR(500)")
        )
        await session.execute(
            text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS purchase_date DATE")
        )
        await session.execute(
            text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS warranty_expiry DATE")
        )
        await session.execute(
            text("ALTER TABLE vehicles ADD COLUMN IF NOT EXISTS odometer_km INTEGER NOT NULL DEFAULT 0")
        )
        await session.execute(
            text("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS service_type VARCHAR(120) NOT NULL DEFAULT 'Kiểm tra tổng quát'")
        )
        await session.execute(
            text("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS odometer_km INTEGER")
        )
        await session.execute(
            text("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS quote_amount DOUBLE PRECISION")
        )
        await session.execute(
            text("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS quote_notes TEXT")
        )
        await session.execute(
            text("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS quote_status VARCHAR(30) NOT NULL DEFAULT 'NOT_SET'")
        )
        await session.commit()


async def ensure_part_table_columns() -> None:
    async with AsyncSession(engine) as session:
        await session.execute(
            text("ALTER TABLE parts ADD COLUMN IF NOT EXISTS brand VARCHAR(80) NOT NULL DEFAULT 'Chưa xác định'")
        )
        await session.execute(
            text("ALTER TABLE parts ALTER COLUMN base_price DROP NOT NULL")
        )
        await session.execute(
            text("ALTER TABLE parts ADD COLUMN IF NOT EXISTS source_url VARCHAR(500)")
        )
        await session.execute(
            text(
                "ALTER TABLE parts ADD COLUMN IF NOT EXISTS "
                "price_is_estimate BOOLEAN NOT NULL DEFAULT false"
            )
        )
        await session.execute(
            text(
                "ALTER TABLE parts ADD COLUMN IF NOT EXISTS price_checked_at TIMESTAMPTZ"
            )
        )
        await session.execute(
            text("ALTER TABLE parts ADD COLUMN IF NOT EXISTS image_url VARCHAR(1000)")
        )
        await session.execute(
            text(
                """
                UPDATE parts
                SET price_is_estimate = true
                WHERE base_price IS NOT NULL
                  AND source_url IS NULL
                  AND price_is_estimate = false
                """
            )
        )
        await session.commit()


async def ensure_service_log_columns() -> None:
    async with AsyncSession(engine) as session:
        await session.execute(
            text(
                "ALTER TABLE services_log ADD COLUMN IF NOT EXISTS "
                "completed_by UUID REFERENCES users(id) ON DELETE SET NULL"
            )
        )
        await session.execute(
            text("ALTER TABLE services_log ADD COLUMN IF NOT EXISTS diagnosis TEXT")
        )
        await session.execute(
            text("ALTER TABLE services_log ADD COLUMN IF NOT EXISTS work_performed TEXT")
        )
        await session.commit()


async def ensure_store_table_columns() -> None:
    async with AsyncSession(engine) as session:
        await session.execute(
            text("ALTER TABLE stores ADD COLUMN IF NOT EXISTS brand VARCHAR(80) NOT NULL DEFAULT 'Dat Bike'")
        )
        await session.execute(
            text("ALTER TABLE stores ADD COLUMN IF NOT EXISTS phone_number VARCHAR(30)")
        )
        await session.execute(
            text("ALTER TABLE stores ADD COLUMN IF NOT EXISTS source_url VARCHAR(500)")
        )
        await session.execute(
            text("ALTER TABLE stores ADD COLUMN IF NOT EXISTS map_url VARCHAR(1000)")
        )
        await session.execute(
            text("ALTER TABLE stores ADD COLUMN IF NOT EXISTS location_precision VARCHAR(30) NOT NULL DEFAULT 'unknown'")
        )
        await session.commit()


async def ensure_store_inventory_unique_pairs() -> None:
    async with AsyncSession(engine) as session:
        duplicates = await session.execute(
            text(
                """
                SELECT store_id, part_id
                FROM store_inventory
                GROUP BY store_id, part_id
                HAVING COUNT(*) > 1
                LIMIT 1
                """
            )
        )
        if duplicates.first() is not None:
            raise RuntimeError(
                "Duplicate store/part inventory rows exist; resolve them before startup."
            )
        await session.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS "
                "uq_store_inventory_store_part ON store_inventory (store_id, part_id)"
            )
        )
        await session.commit()


async def seed_ev_care_stores(session: AsyncSession) -> None:
    existing = await session.execute(text("SELECT COUNT(*) FROM stores"))
    if existing.scalar_one() > 0:
        return
    for branch in DEMO_BRANCHES:
        session.add(store_db.StoreModel(**branch))
    await session.flush()


async def remove_legacy_demo_data() -> None:
    async with AsyncSession(engine) as session:
        demo_user_ids = (
            "'11111111-1111-4111-8111-111111111111',"
            "'22222222-2222-4222-8222-222222222222',"
            "'33333333-3333-4333-8333-333333333333',"
            "'44444444-4444-4444-8444-444444444444'"
        )
        await session.execute(
            text(
                """
                DELETE FROM repair_evidences
                WHERE appointment_id::text LIKE '80000000-0000-4000-8000-%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM service_details
                WHERE part_id::text LIKE '60000000-0000-4000-8000-%'
                   OR service_log_id IN (
                       SELECT id FROM services_log
                       WHERE appointment_id::text LIKE '80000000-0000-4000-8000-%'
                   )
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM services_log
                WHERE appointment_id::text LIKE '80000000-0000-4000-8000-%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM appointments
                WHERE id::text LIKE '80000000-0000-4000-8000-%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM maintenance_reminders
                WHERE vehicle_id::text LIKE '70000000-0000-4000-8000-%'
                   OR owner_id::text IN (""" + demo_user_ids + ")"
            )
        )
        await session.execute(
            text(
                "DELETE FROM support_requests WHERE owner_id::text IN ("
                + demo_user_ids
                + ")"
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM store_inventory
                WHERE part_id::text LIKE '60000000-0000-4000-8000-%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM vehicles
                WHERE id::text LIKE '70000000-0000-4000-8000-%'
                   OR frame_number LIKE 'DATBIKE-DEMO-%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM parts
                WHERE id::text LIKE '60000000-0000-4000-8000-%'
                   OR part_name LIKE '%giá demo%'
                """
            )
        )
        await session.execute(
            text(
                """
                DELETE FROM users
                WHERE id::text IN (""" + demo_user_ids + """)
                   OR email IN (
                       'user@test.com',
                       'staff@test.com',
                       'manager@test.com',
                       'admin@test.com'
                   )
                """
            )
        )
        await session.commit()


async def seed_datbike_parts(session: AsyncSession) -> None:
    products_file = Path(__file__).resolve().parent / "datbike_products.json"
    with products_file.open(encoding="utf-8") as file:
        catalog = json.load(file)
        products = catalog["products"]
        price_checked_at = datetime.fromisoformat(catalog["generatedAt"])

    for product in products:
        if (
            product["id"] not in OFFICIAL_ACCESSORY_IDS
            or product["category"] != "accessory"
            or product["priceMin"] is None
            or product["priceMin"] != product["priceMax"]
        ):
            continue

        await session.execute(
            text(
                """
                INSERT INTO parts (
                    id, brand, part_name, base_price, source_url,
                    price_is_estimate, price_checked_at, image_url, created_at
                )
                VALUES (
                    :id, :brand, :name, :price, :source_url, false,
                    :price_checked_at, :image_url, NOW()
                )
                ON CONFLICT (id) DO UPDATE SET
                    brand=EXCLUDED.brand,
                    part_name=EXCLUDED.part_name,
                    base_price=EXCLUDED.base_price,
                    source_url=EXCLUDED.source_url,
                    price_is_estimate=false,
                    price_checked_at=EXCLUDED.price_checked_at,
                    image_url=EXCLUDED.image_url
                """
            ),
            {
                "id": uuid5(NAMESPACE_URL, product["url"]),
                "brand": "Dat Bike",
                "name": product["name"][:100],
                "price": product["priceMin"],
                "source_url": product["url"],
                "price_checked_at": price_checked_at,
                "image_url": product.get("imageUrl"),
            },
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    await ensure_user_table_columns()
    await ensure_vehicle_table_columns()
    await ensure_part_table_columns()
    await ensure_service_log_columns()
    await ensure_store_table_columns()
    await ensure_store_inventory_unique_pairs()
    await remove_legacy_demo_data()
    async with AsyncSession(engine) as session:
        await seed_ev_care_stores(session)
        await seed_datbike_parts(session)
        await session.commit()
    yield

app = FastAPI(
    title="Electric Bike Maintenance API",
    lifespan=lifespan
)
install_api_response_handling(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|192\.168\.[0-9]+\.[0-9]+)(:[0-9]+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/media", StaticFiles(directory=UPLOAD_DIR), name="media")

app.include_router(users.router, prefix="/api/v1")
app.include_router(customer_tools.router, prefix="/api/v1")
app.include_router(payments.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(vehicles.router, prefix="/api/v1")
app.include_router(stores.router, prefix="/api/v1")
app.include_router(appointments.router, prefix="/api/v1")
app.include_router(parts.router, prefix="/api/v1")
app.include_router(service_logs.router, prefix="/api/v1")
app.include_router(repair_evidences.router, prefix="/api/v1")
app.include_router(store_inventory.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Electric Bike Maintenance API is running"}