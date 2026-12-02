from collections import defaultdict
from datetime import datetime, timezone
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database.models.store_inventory_db import StoreInventoryModel
from app.schemas.appointment_schema import ServicePartUse


async def consume_service_parts(
    session: AsyncSession,
    store_id: UUID,
    details: list[ServicePartUse],
) -> None:
    requested: dict[UUID, int] = defaultdict(int)
    for detail in details:
        requested[detail.part_id] += detail.quantity
    if not requested:
        return

    result = await session.exec(
        select(StoreInventoryModel)
        .where(
            StoreInventoryModel.store_id == store_id,
            StoreInventoryModel.part_id.in_(requested),
        )
        .with_for_update()
    )
    inventory = {item.part_id: item for item in result.all()}
    for part_id, quantity in requested.items():
        item = inventory.get(part_id)
        if item is None:
            raise ValueError(f"part_not_stocked:{part_id}")
        if item.stock_quantity < quantity:
            raise ValueError(f"insufficient_stock:{part_id}")

    now = datetime.now(timezone.utc)
    for part_id, quantity in requested.items():
        item = inventory[part_id]
        item.stock_quantity -= quantity
        item.last_updated = now
