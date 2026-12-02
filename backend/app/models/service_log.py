from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class ServiceLog:
    id: UUID
    appointment_id: UUID
    total_amount: float
    completed_at: datetime
    completed_by: UUID | None = None
    diagnosis: str | None = None
    work_performed: str | None = None