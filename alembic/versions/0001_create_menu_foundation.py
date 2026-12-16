"""create restaurant branch and menu foundation

Revision ID: 0001_menu_foundation
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_menu_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    id_type = postgresql.UUID(as_uuid=True)
    op.create_table("restaurants",
        sa.Column("id", id_type, primary_key=True), sa.Column("name", sa.String(150), nullable=False),
        sa.Column("slug", sa.String(100), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()), sa.UniqueConstraint("slug"))
    op.create_index("ix_restaurants_slug", "restaurants", ["slug"])
    op.create_table("branches",
        sa.Column("id", id_type, primary_key=True), sa.Column("restaurant_id", id_type, sa.ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False), sa.Column("slug", sa.String(100), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("restaurant_id", "slug", name="uq_branches_restaurant_id_slug"))
    op.create_index("ix_branches_restaurant_id", "branches", ["restaurant_id"])
    op.create_table("menu_categories",
        sa.Column("id", id_type, primary_key=True), sa.Column("branch_id", id_type, sa.ForeignKey("branches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False), sa.Column("slug", sa.String(100), nullable=False), sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.true()), sa.UniqueConstraint("branch_id", "slug", name="uq_menu_categories_branch_id_slug"))
    op.create_index("ix_menu_categories_branch_id", "menu_categories", ["branch_id"])
    op.create_table("menu_items",
        sa.Column("id", id_type, primary_key=True), sa.Column("category_id", id_type, sa.ForeignKey("menu_categories.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False), sa.Column("description", sa.Text()), sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("image_url", sa.String(500)), sa.Column("is_vegetarian", sa.Boolean(), nullable=False, server_default=sa.false()), sa.Column("is_available", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"))
    op.create_index("ix_menu_items_category_id", "menu_items", ["category_id"])


def downgrade() -> None:
    op.drop_table("menu_items"); op.drop_table("menu_categories"); op.drop_table("branches"); op.drop_index("ix_restaurants_slug", table_name="restaurants"); op.drop_table("restaurants")
