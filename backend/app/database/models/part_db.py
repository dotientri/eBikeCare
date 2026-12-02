from sqlmodel import SQLModel, Field
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

class PartModel(SQLModel, table=True):
    __tablename__ = "parts"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    brand: str = Field(default="Chưa xác định", max_length=80)
    part_name: str = Field(max_length=100)
    base_price: float | None = None
    source_url: Optional[str] = Field(default=None, max_length=500)
    price_is_estimate: bool = Field(default=False)
    price_checked_at: datetime | None = None
    image_url: Optional[str] = Field(default=None, max_length=1000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))