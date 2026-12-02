from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import DatabaseSession, require_admin
from app.schemas.inventory import InventoryRead, StockAdjustment
from app.schemas.product import ProductCreate, ProductRead
from app.services.inventory import InventoryNotFound, StockConflict, adjust_stock, get_inventory
from app.services.products import SkuAlreadyExists, create_product, list_products

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
    responses={
        401: {"description": "Missing or invalid token"},
        403: {"description": "Admin access required"},
        409: {"description": "SKU already exists"},
    },
)
def add_product(payload: ProductCreate, session: DatabaseSession) -> ProductRead:
    try:
        product = create_product(session, payload)
    except SkuAlreadyExists:
        raise HTTPException(status_code=409, detail="SKU already exists") from None
    return ProductRead.model_validate(product)


@router.get("")
def browse_products(
    session: DatabaseSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProductRead]:
    return [ProductRead.model_validate(product) for product in list_products(session, limit, offset)]


@router.get("/{product_id}/inventory", responses={404: {"description": "Inventory not found"}})
def read_product_inventory(product_id: UUID, session: DatabaseSession) -> InventoryRead:
    try:
        inventory = get_inventory(session, product_id)
    except InventoryNotFound:
        raise HTTPException(status_code=404, detail="Product inventory not found") from None
    return InventoryRead.model_validate(inventory)


@router.patch(
    "/{product_id}/inventory",
    dependencies=[Depends(require_admin)],
    responses={
        401: {"description": "Missing or invalid token"},
        403: {"description": "Admin access required"},
        404: {"description": "Inventory not found"},
        409: {"description": "Adjustment would put stock outside the supported range"},
    },
)
def update_product_inventory(
    product_id: UUID, payload: StockAdjustment, session: DatabaseSession
) -> InventoryRead:
    try:
        inventory = adjust_stock(session, product_id, payload.delta)
    except InventoryNotFound:
        raise HTTPException(status_code=404, detail="Product inventory not found") from None
    except StockConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    return InventoryRead.model_validate(inventory)
