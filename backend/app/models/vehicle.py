from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from datetime import date, datetime

@dataclass
class Vehicle:
    vehicle_id: UUID
    owner_id: UUID
    frame_number: str
    vehicle_model: Optional[str]
    photo_url: Optional[str]
    battery_health: int
    created_at: datetime
    vehicle_brand: str = "Chưa xác định"
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    odometer_km: int = 0

    @property
    def id(self) -> UUID:
        return self.vehicle_id