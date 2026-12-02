
from datetime import datetime
from typing import Optional
from uuid import UUID

from app.models.store_status import StoreStatus


class Store:
    id: UUID
    store_name: str
    brand: str
    store_address: Optional[str]
    store_phone_number: Optional[str]
    store_status: StoreStatus
    latitude: Optional[float]
    longitude: Optional[float]
    phone_number: Optional[str]
    source_url: Optional[str]
    map_url: Optional[str]
    location_precision: str
    created_at: Optional[datetime]

    def __init__(
        self,
        id: UUID,
        store_name: str,
        brand: str = "Dat Bike",
        store_address: Optional[str] = None,
        store_phone_number: Optional[str] = None,
        store_status: Optional[StoreStatus | str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        phone_number: Optional[str] = None,
        source_url: Optional[str] = None,
        map_url: Optional[str] = None,
        location_precision: str = "unknown",
        created_at: Optional[datetime] = None,
        address: Optional[str] = None,
        status: Optional[StoreStatus | str] = None,
        **kwargs,
    ):
        self.id = id
        self.store_name = store_name
        self.brand = brand
        self.store_address = store_address if store_address is not None else address
        self.store_phone_number = store_phone_number

        if store_status is not None:
            self.store_status = StoreStatus(store_status)
        elif status is not None:
            self.store_status = StoreStatus(status)
        else:
            self.store_status = StoreStatus.OPEN

        self.latitude = latitude
        self.longitude = longitude
        self.phone_number = phone_number
        self.source_url = source_url
        self.map_url = map_url
        self.location_precision = location_precision
        self.created_at = created_at

    @property
    def address(self) -> Optional[str]:
        return self.store_address

    @property
    def status(self) -> StoreStatus:
        return self.store_status

    def __repr__(self) -> str:
        return (
            f"Store(id={self.id}, store_name={self.store_name}, "
            f"store_address={self.store_address}, store_status={self.store_status})"
        )
    