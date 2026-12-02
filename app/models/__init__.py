"""SQLAlchemy domain models exposed for Alembic metadata discovery."""

from app.models.inventory import Inventory
from app.models.inventory_reservation import InventoryReservation
from app.models.notification import Notification
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.outbox_event import OutboxEvent
from app.models.payment_transaction import PaymentTransaction
from app.models.processed_event import ProcessedEvent
from app.models.product import Product
from app.models.user import User

__all__ = [
    "Inventory",
    "InventoryReservation",
    "Notification",
    "Order",
    "OrderItem",
    "OutboxEvent",
    "PaymentTransaction",
    "ProcessedEvent",
    "Product",
    "User",
]

