from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class StoreInventoryCreate(BaseModel):
    store_id: UUID
    part_id: UUID
    stock_quantity: int

class StoreInventoryResponse(BaseModel):
    id: UUID
    store_id: UUID
    part_id: UUID
    stock_quantity: int
    last_updated: datetime

    class Config:
        from_attributes = True