from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime

class StoreInventoryModel(SQLModel, table=True):
    __tablename__ = "store_inventory"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    store_id: UUID = Field(foreign_key="stores.id")
    part_id: UUID = Field(foreign_key="parts.id")
    stock_quantity: int = Field(default=0)
    last_updated: datetime = Field(default_factory=datetime.utcnow)