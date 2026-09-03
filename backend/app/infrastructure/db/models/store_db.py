from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

class StoreModel(SQLModel, table=True):
    __tablename__ = "stores"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    store_name: str = Field(max_length=150)
    address: Optional[str] = Field(default=None)
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)
    status: str = Field(default="ACTIVE")
    created_at: datetime = Field(default_factory=datetime.utcnow)