from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_STOCK_QUANTITY = 2_147_483_647


class StockAdjustment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    delta: int = Field(
        strict=True,
        ge=-MAX_STOCK_QUANTITY,
        le=MAX_STOCK_QUANTITY,
        description="Positive to add available units, negative to remove them.",
    )

    @field_validator("delta")
    @classmethod
    def reject_zero(cls, delta: int) -> int:
        if delta == 0:
            raise ValueError("Stock adjustment must be non-zero")
        return delta


class InventoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: UUID
    available_quantity: int
    reserved_quantity: int
