from pydantic import BaseModel, Field, field_validator, model_validator
from uuid import UUID
from datetime import datetime

class PartCreate(BaseModel):
    part_name: str = Field(..., max_length=100)
    brand: str = Field(default="Chưa xác định", max_length=80)
    base_price: float | None = Field(default=None, ge=0)
    source_url: str | None = Field(default=None, max_length=500)
    image_url: str | None = Field(default=None, max_length=1000)
    price_is_estimate: bool = False

    @model_validator(mode="after")
    def price_needs_source(self):
        if (
            self.base_price is not None
            and not self.source_url
            and not self.price_is_estimate
        ):
            raise ValueError("published_price_requires_source_url")
        return self


class PartResponse(BaseModel):
    id: UUID = Field(validation_alias="part_id")
    brand: str = "Chưa xác định"
    part_name: str
    base_price: float | None
    source_url: str | None = None
    price_is_estimate: bool = False
    price_checked_at: datetime | None = None
    image_url: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class PartReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=10, max_length=1000)

    @field_validator("comment")
    @classmethod
    def comment_must_have_content(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 10:
            raise ValueError("review_comment_too_short")
        return value


class PartReviewItem(BaseModel):
    id: UUID
    reviewer_name: str
    rating: int
    comment: str
    created_at: datetime
    is_mine: bool


class PartReviewsResponse(BaseModel):
    average_rating: float
    review_count: int
    my_rating: int | None
    my_comment: str | None
    reviews: list[PartReviewItem]