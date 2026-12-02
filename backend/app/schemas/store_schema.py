from pydantic import BaseModel, Field, model_validator
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.store_status import StoreStatus

class StoreCreate(BaseModel):
    store_name: str = Field(..., max_length=150)
    brand: str = Field(default="Đa hãng", max_length=80)
    address: str = Field(..., min_length=5)
    latitude: float = Field(ge=10.3, le=11.2)
    longitude: float = Field(ge=106.3, le=107.1)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    source_url: Optional[str] = Field(default=None, max_length=500)
    map_url: Optional[str] = Field(default=None, max_length=1000)
    location_precision: str = Field(default="unknown", max_length=30)
    status: StoreStatus = Field(default=StoreStatus.OPEN)

    @model_validator(mode="after")
    def store_must_be_in_ho_chi_minh_city(self):
        if "hồ chí minh" not in self.address.casefold():
            raise ValueError("store_must_be_in_ho_chi_minh_city")
        return self

class StoreResponse(BaseModel):
    id: UUID
    store_name: str
    brand: str = "Dat Bike"
    address: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    phone_number: Optional[str] = None
    source_url: Optional[str] = None
    map_url: Optional[str] = None
    location_precision: str = "unknown"
    status: StoreStatus
    created_at: datetime

    class Config:
        from_attributes = True