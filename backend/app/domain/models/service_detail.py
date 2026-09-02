from dataclasses import dataclass
from uuid import UUID

@dataclass
class ServiceDetail:
    id: UUID
    service_log_id: UUID
    part_id: UUID
    quantity: int
    price_applied: float