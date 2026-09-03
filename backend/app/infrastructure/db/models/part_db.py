from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime

class PartModel(SQLModel, table=True):
    __tablename__ = "parts"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    part_name: str = Field(max_length=100)
    base_price: float
    created_at: datetime = Field(default_factory=datetime.utcnow)