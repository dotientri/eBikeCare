from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.domain.models.store_status import StoreStatus

class StoreCreate(BaseModel):
    store_name: str = Field(..., max_length=150)
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: StoreStatus = Field(default=StoreStatus.ACTIVE)

class StoreResponse(BaseModel):
    id: UUID
    store_name: str
    address: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    status: StoreStatus
    created_at: datetime

    class Config:
        from_attributes = True