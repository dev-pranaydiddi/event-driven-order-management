from collections.abc import Sequence

from psycopg.errors import UniqueViolation
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.models.product import Product
from app.schemas.product import ProductCreate


class SkuAlreadyExists(Exception):
    """A product already uses this SKU."""


def create_product(session: Session, payload: ProductCreate) -> Product:
    product = Product(**payload.model_dump())
    session.add(product)
    try:
        # Looking up the admin may already have opened a transaction on this session.
        session.flush()
        session.add(Inventory(product_id=product.id))
        session.refresh(product)
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if (
            isinstance(exc.orig, UniqueViolation)
            and exc.orig.diag.constraint_name == "uq_products_sku"
        ):
            raise SkuAlreadyExists from exc
        raise
    return product


def list_products(session: Session, limit: int, offset: int) -> Sequence[Product]:
    query = (
        select(Product)
        .where(Product.is_active.is_(True))
        .order_by(Product.name, Product.id)
        .offset(offset)
        .limit(limit)
    )
    return session.scalars(query).all()
