
from typing import Optional
from uuid import UUID

from click import Option

from backend.app.domain.models.store_status import StoreStatus


class Store:
    id: UUID
    store_name: str
    store_address: Optional[str]
    store_phone_number: Optional[str]
    store_status: StoreStatus
    latitude: Optional[float]
    longitude: Optional[float]
    created_at: Optional[str]
    
    