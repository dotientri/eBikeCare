from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class Part:
    id: UUID
    part_name: str
    base_price: float
    created_at: datetime