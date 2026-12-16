"""Insert a repeatable local demo restaurant and menu.

Run after migrations with:
    python scripts/seed_demo_data.py
"""

from decimal import Decimal

from sqlalchemy import select

from app.database.session import SessionLocal
from app.modules.menu.models import Branch, MenuCategory, MenuItem, Restaurant
from app.modules.tables.models import RestaurantTable


def seed_demo_data() -> None:
    with SessionLocal.begin() as db:
        restaurant = db.scalar(
            select(Restaurant).where(Restaurant.slug == "spice-route")
        )
        if restaurant is None:
            restaurant = Restaurant(name="Spice Route", slug="spice-route")
            db.add(restaurant)
            db.flush()

        branch = db.scalar(
            select(Branch).where(
                Branch.restaurant_id == restaurant.id,
                Branch.slug == "downtown",
            )
        )
        if branch is None:
            branch = Branch(
                restaurant_id=restaurant.id,
                name="Downtown Branch",
                slug="downtown",
            )
            db.add(branch)
            db.flush()

        for table_number in ("T1", "T2", "T3", "T4"):
            table = db.scalar(select(RestaurantTable).where(
                RestaurantTable.branch_id == branch.id,
                RestaurantTable.table_number == table_number,
            ))
            if table is None:
                db.add(RestaurantTable(branch_id=branch.id, table_number=table_number))

        menu = [
            (
                "Starters",
                1,
                [
                    ("Paneer Tikka", "Smoky cottage cheese with peppers", "249.00", True),
                    ("Chicken Wings", "Crispy wings with house sauce", "299.00", False),
                ],
            ),
            (
                "Main Course",
                2,
                [
                    ("Butter Chicken", "Creamy tomato curry", "399.00", False),
                    ("Dal Makhani", "Slow-cooked black lentils", "249.00", True),
                ],
            ),
            (
                "Beverages",
                3,
                [
                    ("Masala Chaas", "Spiced buttermilk", "99.00", True),
                    ("Fresh Lime Soda", "Sweet or salted", "129.00", True),
                ],
            ),
        ]

        for category_name, category_order, items in menu:
            category_slug = category_name.lower().replace(" ", "-")
            category = db.scalar(
                select(MenuCategory).where(
                    MenuCategory.branch_id == branch.id,
                    MenuCategory.slug == category_slug,
                )
            )
            if category is None:
                category = MenuCategory(
                    branch_id=branch.id,
                    name=category_name,
                    slug=category_slug,
                    sort_order=category_order,
                )
                db.add(category)
                db.flush()

            for item_name, description, price, vegetarian in items:
                exists = db.scalar(
                    select(MenuItem).where(
                        MenuItem.category_id == category.id,
                        MenuItem.name == item_name,
                    )
                )
                if exists is None:
                    db.add(
                        MenuItem(
                            category_id=category.id,
                            name=item_name,
                            description=description,
                            price=Decimal(price),
                            is_vegetarian=vegetarian,
                            sort_order=1,
                        )
                    )

    print("Demo menu ready: spice-route / downtown")


if __name__ == "__main__":
    seed_demo_data()
