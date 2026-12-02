from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class StoreInventoryCreate(BaseModel):
    store_id: UUID
    part_id: UUID
    stock_quantity: int = Field(ge=0)

class StoreInventoryResponse(BaseModel):
    id: UUID
    store_id: UUID
    part_id: UUID
    stock_quantity: int
    last_updated: datetime

    class Config:
        from_attributes = True