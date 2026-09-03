from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.infrastructure.db.session import engine
from app.infrastructure.db.models.user_db import SQLModel
from app.api.api_router import api_router
from app.infrastructure.db.models import (
    store_db, vehicle_db, part_db, store_inventory_db, 
    appointment_db, repair_evidence_db, service_log_db, service_detail_db
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield

app = FastAPI(
    title="Electric Vehicle Maintenance API",
    lifespan=lifespan
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Hệ thống bảo hành xe máy điện đã khởi động thành công"}