from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class PartReviewModel(SQLModel, table=True):
    __tablename__ = "part_reviews"
    __table_args__ = (
        UniqueConstraint("part_id", "user_id", name="uq_part_reviews_part_user"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    part_id: UUID = Field(foreign_key="parts.id", index=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=10, max_length=1000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
