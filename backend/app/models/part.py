from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class Part:
    part_id: UUID
    part_name: str
    base_price: float | None
    created_at: datetime
    brand: str = "Chưa xác định"
    source_url: str | None = None
    price_is_estimate: bool = False
    price_checked_at: datetime | None = None
    image_url: str | None = None