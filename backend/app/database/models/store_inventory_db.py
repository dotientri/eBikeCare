from sqlmodel import SQLModel, Field
from sqlalchemy import UniqueConstraint
from uuid import UUID, uuid4
from datetime import datetime, timezone

class StoreInventoryModel(SQLModel, table=True):
    __tablename__ = "store_inventory"
    __table_args__ = (
        UniqueConstraint("store_id", "part_id", name="uq_store_inventory_store_part"),
    )
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    store_id: UUID = Field(foreign_key="stores.id")
    part_id: UUID = Field(foreign_key="parts.id")
    stock_quantity: int = Field(default=0)
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))