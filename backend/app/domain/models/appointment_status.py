from enum import Enum

class AppointmentStatus(str, Enum):
    PENDING = 'PENDING'
    IN_PROGRESS = 'IN_PROGRESS'
    WAITING_FOR_APPROVAL = 'WAITING_FOR_APPROVAL'
    COMPLETED = 'COMPLETED'
    CANCELLED = 'CANCELLED'