from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.schemas.inventory import MAX_STOCK_QUANTITY


class InventoryNotFound(Exception):
    """There is no inventory row for this product."""


class StockConflict(Exception):
    """The resulting available quantity would be outside the supported range."""


def get_inventory(session: Session, product_id: UUID) -> Inventory:
    inventory = session.get(Inventory, product_id)
    if inventory is None:
        raise InventoryNotFound
    return inventory


def adjust_stock(session: Session, product_id: UUID, delta: int) -> Inventory:
    # Keep competing stock changes from reading the same starting quantity.
    inventory = session.scalar(
        select(Inventory).where(Inventory.product_id == product_id).with_for_update()
    )
    if inventory is None:
        raise InventoryNotFound

    available = inventory.available_quantity + delta
    if available < 0:
        raise StockConflict("Insufficient available stock")
    if available > MAX_STOCK_QUANTITY:
        raise StockConflict("Available stock would exceed the supported maximum")

    inventory.available_quantity = available
    session.commit()
    return inventory
