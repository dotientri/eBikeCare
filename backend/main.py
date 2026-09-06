from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.infrastructure.db.session import engine
from app.infrastructure.db.models.user_db import SQLModel
from app.presentation.api.endpoints.v1 import (
    appointments,
    parts,
    repair_evidences,
    service_logs,
    stores,
    store_inventory,
    users,
    vehicles,
)
from app.infrastructure.db.models import (
    store_db, vehicle_db, part_db, store_inventory_db, 
    appointment_db, repair_evidence_db, service_log_db, service_detail_db
)
from app.presentation.api.response_handler import install_api_response_handling
from app.infrastructure.config import UPLOAD_DIR

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield

app = FastAPI(
    title="Electric Vehicle Maintenance API",
    lifespan=lifespan
)
install_api_response_handling(app)
app.mount("/media", StaticFiles(directory=UPLOAD_DIR), name="media")

app.include_router(users.router, prefix="/api/v1")
app.include_router(vehicles.router, prefix="/api/v1")
app.include_router(stores.router, prefix="/api/v1")
app.include_router(appointments.router, prefix="/api/v1")
app.include_router(parts.router, prefix="/api/v1")
app.include_router(service_logs.router, prefix="/api/v1")
app.include_router(repair_evidences.router, prefix="/api/v1")
app.include_router(store_inventory.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Hệ thống bảo hành xe máy điện đã khởi động thành công"}