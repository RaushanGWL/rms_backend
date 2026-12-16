"""create customer sessions

Revision ID: 0002_customer_sessions
Revises: 0001_menu_foundation
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_customer_sessions"
down_revision = "0001_menu_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    id_type = postgresql.UUID(as_uuid=True)
    op.create_table(
        "customer_sessions",
        sa.Column("id", id_type, primary_key=True),
        sa.Column("restaurant_id", id_type, sa.ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("branch_id", id_type, sa.ForeignKey("branches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("mobile_number", sa.String(20), nullable=False),
        sa.Column("session_token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_customer_sessions_restaurant_id", "customer_sessions", ["restaurant_id"])
    op.create_index("ix_customer_sessions_branch_id", "customer_sessions", ["branch_id"])
    op.create_index("ix_customer_sessions_expires_at", "customer_sessions", ["expires_at"])


def downgrade() -> None:
    op.drop_table("customer_sessions")
