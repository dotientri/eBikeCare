from fastapi import APIRouter
from app.api.endpoints import users, vehicles, stores, appointments

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(vehicles.router)
api_router.include_router(stores.router)
api_router.include_router(appointments.router)