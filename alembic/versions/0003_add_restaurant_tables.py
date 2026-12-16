"""add restaurant tables and link customer sessions

Revision ID: 0003_restaurant_tables
Revises: 0002_customer_sessions
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_restaurant_tables"
down_revision = "0002_customer_sessions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    id_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "restaurant_tables",
        sa.Column("id", id_type, primary_key=True),
        sa.Column("branch_id", id_type, sa.ForeignKey("branches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("table_number", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("branch_id", "table_number", name="uq_restaurant_tables_branch_id_table_number"),
    )
    op.create_index("ix_restaurant_tables_branch_id", "restaurant_tables", ["branch_id"])
    op.add_column("customer_sessions", sa.Column("table_id", id_type, sa.ForeignKey("restaurant_tables.id", ondelete="SET NULL"), nullable=True))
    op.create_index("ix_customer_sessions_table_id", "customer_sessions", ["table_id"])


def downgrade() -> None:
    op.drop_index("ix_customer_sessions_table_id", table_name="customer_sessions")
    op.drop_column("customer_sessions", "table_id")
    op.drop_table("restaurant_tables")
