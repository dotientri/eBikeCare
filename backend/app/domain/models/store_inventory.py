from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class StoreInventory:
    inventory_id: UUID
    store_id: UUID
    part_id: UUID
    stock_quantity: int
    last_updated: datetime