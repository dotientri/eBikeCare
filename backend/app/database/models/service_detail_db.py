from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4

class ServiceDetailModel(SQLModel, table=True):
    __tablename__ = "service_details"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    service_log_id: UUID = Field(foreign_key="services_log.id")
    part_id: UUID = Field(foreign_key="parts.id")
    quantity: int
    price_applied: float