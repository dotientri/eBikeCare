from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from datetime import datetime

@dataclass
class RepairEvidence:
    id: UUID
    appointment_id: UUID
    part_name: str
    photo_url: str
    uploaded_by: Optional[UUID]
    uploaded_at: datetime