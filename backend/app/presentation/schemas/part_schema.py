from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class PartCreate(BaseModel):
    part_name: str = Field(..., max_length=100)
    base_price: float

class PartResponse(BaseModel):
    id: UUID
    part_name: str
    base_price: float
    created_at: datetime

    class Config:
        from_attributes = True