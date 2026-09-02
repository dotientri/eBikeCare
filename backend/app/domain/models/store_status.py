
from enum import Enum


class StoreStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    OVERLOADED = "OVERLOADED"