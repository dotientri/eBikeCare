from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from datetime import datetime

@dataclass
class Vehicle:
    vehicle_id: UUID
    owner_id: UUID
    frame_number: str
    vehicle_model: Optional[str]
    photo_url: Optional[str]
    battery_health: int
    created_at: datetime