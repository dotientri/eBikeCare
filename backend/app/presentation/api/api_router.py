from fastapi import APIRouter
from app.presentation.api.endpoints.v1 import appointments, parts, repair_evidences, service_logs, stores, store_inventory, users, vehicles

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(vehicles.router)
api_router.include_router(stores.router)
api_router.include_router(appointments.router)
api_router.include_router(parts.router)
api_router.include_router(service_logs.router)
api_router.include_router(repair_evidences.router)
api_router.include_router(store_inventory.router)