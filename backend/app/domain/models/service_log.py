from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class ServiceLog:
    id: UUID
    appointment_id: UUID
    total_amount: float
    completed_at: datetime