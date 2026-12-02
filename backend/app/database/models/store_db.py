from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class StoreModel(SQLModel, table=True):
    __tablename__ = "stores"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    brand: str = Field(default="Dat Bike", max_length=80)
    store_name: str = Field(max_length=150)
    address: Optional[str] = Field(default=None)
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)
    phone_number: Optional[str] = Field(default=None, max_length=30)
    source_url: Optional[str] = Field(default=None, max_length=500)
    map_url: Optional[str] = Field(default=None, max_length=1000)
    location_precision: str = Field(default="unknown", max_length=30)
    status: str = Field(default="OPEN")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))