"""add open table sessions for dine-in ordering

Revision ID: 0005_table_sessions
Revises: 0004_orders
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0005_table_sessions"
down_revision = "0004_orders"
branch_labels = None
depends_on = None


def upgrade() -> None:
    id_type = postgresql.UUID(as_uuid=True)
    op.create_table("table_sessions",
        sa.Column("id", id_type, primary_key=True),
        sa.Column("restaurant_id", id_type, sa.ForeignKey("restaurants.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("branch_id", id_type, sa.ForeignKey("branches.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("table_id", id_type, sa.ForeignKey("restaurant_tables.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="open"),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
    )
    for column in ("restaurant_id", "branch_id", "table_id", "status"):
        op.create_index(f"ix_table_sessions_{column}", "table_sessions", [column])
    op.add_column("customer_sessions", sa.Column("table_session_id", id_type, sa.ForeignKey("table_sessions.id", ondelete="SET NULL"), nullable=True))
    op.create_index("ix_customer_sessions_table_session_id", "customer_sessions", ["table_session_id"])
    op.add_column("orders", sa.Column("table_session_id", id_type, sa.ForeignKey("table_sessions.id", ondelete="SET NULL"), nullable=True))
    op.create_index("ix_orders_table_session_id", "orders", ["table_session_id"])


def downgrade() -> None:
    op.drop_index("ix_orders_table_session_id", table_name="orders")
    op.drop_column("orders", "table_session_id")
    op.drop_index("ix_customer_sessions_table_session_id", table_name="customer_sessions")
    op.drop_column("customer_sessions", "table_session_id")
    op.drop_table("table_sessions")
