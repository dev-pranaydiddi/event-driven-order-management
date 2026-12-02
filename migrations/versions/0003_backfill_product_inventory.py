"""Create zero-stock inventory rows for existing products."""

from alembic import op

revision = "0003_backfill_product_inventory"
down_revision = "ada34c7193e9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO inventory (product_id, available_quantity, reserved_quantity)
        SELECT id, 0, 0
        FROM products
        WHERE NOT EXISTS (
            SELECT 1 FROM inventory WHERE inventory.product_id = products.id
        )
        ON CONFLICT (product_id) DO NOTHING
        """
    )


def downgrade() -> None:
    # A backfilled row may now contain real stock. Preserve inventory on downgrade.
    pass
