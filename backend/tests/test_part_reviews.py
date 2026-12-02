from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.api.routes.parts import save_part_review
from app.database.models.part_db import PartModel
from app.database.models.part_review_db import PartReviewModel
from app.database.models.user_db import UserModel
from app.schemas.part_schema import PartReviewCreate


def test_part_review_rejects_rating_outside_one_to_five():
    with pytest.raises(ValidationError):
        PartReviewCreate(rating=6, comment="Useful part for my bike")


def test_part_review_rejects_short_or_whitespace_comments():
    with pytest.raises(ValidationError):
        PartReviewCreate(rating=5, comment="   short  ")


@pytest.mark.asyncio
async def test_non_customer_cannot_submit_part_review():
    user = UserModel(
        id=uuid4(),
        full_name="Store Staff",
        password_hash="not-a-real-password",
        role="staff",
    )

    with pytest.raises(HTTPException) as error:
        await save_part_review(
            uuid4(),
            PartReviewCreate(rating=5, comment="A valid and useful review"),
            session=None,
            current_user=user,
        )

    assert error.value.status_code == 403
    assert error.value.detail == "customer_role_required"


@pytest.mark.asyncio
async def test_customer_review_is_saved_and_returned_in_aggregate():
    part_id = uuid4()
    user = UserModel(
        id=uuid4(),
        full_name="EV Care Customer",
        password_hash="not-a-real-password",
        role="user",
    )

    class _Result:
        def __init__(self, rows=()):
            self.rows = rows

        def first(self):
            return self.rows[0] if self.rows else None

        def all(self):
            return self.rows

    class _Session:
        review = None
        query_count = 0

        async def get(self, model, _record_id):
            if model is PartModel:
                return PartModel(id=part_id, part_name="Brake pads")
            return None

        async def exec(self, _statement):
            self.query_count += 1
            if self.query_count == 1:
                return _Result()
            return _Result([(self.review, user.full_name)])

        def add(self, review):
            self.review = review

        async def commit(self):
            return None

        async def rollback(self):
            return None

    result = await save_part_review(
        part_id,
        PartReviewCreate(rating=4, comment="Stops smoothly and feels durable."),
        session=_Session(),
        current_user=user,
    )

    assert result.average_rating == 4
    assert result.review_count == 1
    assert result.my_rating == 4
    assert result.reviews[0].reviewer_name == "EV Care Customer"
    assert result.reviews[0].is_mine is True
