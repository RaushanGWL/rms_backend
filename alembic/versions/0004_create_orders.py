"""create orders and order items

Revision ID: 0004_orders
Revises: 0003_restaurant_tables
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0004_orders"
down_revision = "0003_restaurant_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    id_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "orders",
        sa.Column("id", id_type, primary_key=True),
        sa.Column("restaurant_id", id_type, sa.ForeignKey("restaurants.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("branch_id", id_type, sa.ForeignKey("branches.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("table_id", id_type, sa.ForeignKey("restaurant_tables.id", ondelete="SET NULL")),
        sa.Column("customer_session_id", id_type, sa.ForeignKey("customer_sessions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("status", sa.String(30), nullable=False, server_default="pending"),
        sa.Column("subtotal", sa.Numeric(10, 2), nullable=False),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    for column in ("restaurant_id", "branch_id", "table_id", "customer_session_id", "status"):
        op.create_index(f"ix_orders_{column}", "orders", [column])
    op.create_table(
        "order_items",
        sa.Column("id", id_type, primary_key=True),
        sa.Column("order_id", id_type, sa.ForeignKey("orders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("menu_item_id", id_type, sa.ForeignKey("menu_items.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("item_name_snapshot", sa.String(150), nullable=False),
        sa.Column("unit_price_snapshot", sa.Numeric(10, 2), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("special_instruction", sa.Text()),
    )
    op.create_index("ix_order_items_order_id", "order_items", ["order_id"])


def downgrade() -> None:
    op.drop_table("order_items")
    op.drop_table("orders")
