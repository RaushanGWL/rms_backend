import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.customer_auth import get_current_customer_session
from app.database.session import get_db
from app.modules.menu.models import Branch, MenuCategory, MenuItem, Restaurant
from app.modules.menu.schemas import PublicMenuResponse
from app.modules.users.models import CustomerSession
from app.modules.users.schemas import CustomerSessionCreate, CustomerSessionMeResponse, CustomerSessionResponse
from app.modules.tables.models import RestaurantTable
from app.modules.tables.session_models import TableSession
from app.modules.orders.models import Order, OrderItem
from app.modules.orders.schemas import OrderCreate, OrderItemResponse, OrderResponse, TableBillResponse

router = APIRouter()


@router.post(
    "/public/restaurants/{restaurant_slug}/branches/{branch_slug}/customer-sessions",
    response_model=CustomerSessionResponse,
    status_code=201,
    tags=["customer-session"],
)
def create_customer_session(
    restaurant_slug: str,
    branch_slug: str,
    payload: CustomerSessionCreate,
    db: Session = Depends(get_db),
) -> CustomerSessionResponse:
    branch = db.scalar(
        select(Branch).join(Branch.restaurant).where(
            Restaurant.slug == restaurant_slug, Branch.slug == branch_slug,
            Restaurant.is_active.is_(True), Branch.is_active.is_(True),
        )
    )
    if branch is None:
        raise AppException(status_code=404, detail="Restaurant branch not found")

    table = db.scalar(select(RestaurantTable).where(
        RestaurantTable.branch_id == branch.id,
        RestaurantTable.table_number == payload.table_number.strip(),
        RestaurantTable.is_active.is_(True),
    ))
    if table is None:
        raise AppException(status_code=404, detail="Restaurant table not found")

    table_session = db.scalar(select(TableSession).where(
        TableSession.table_id == table.id,
        TableSession.status == "open",
    ))
    if table_session is None:
        table_session = TableSession(
            restaurant_id=branch.restaurant_id,
            branch_id=branch.id,
            table_id=table.id,
        )
        db.add(table_session)
        db.flush()

    raw_token = secrets.token_urlsafe(32)
    session = CustomerSession(
        restaurant_id=branch.restaurant_id,
        branch_id=branch.id,
        table_id=table.id,
        table_session_id=table_session.id,
        name=payload.name.strip(),
        mobile_number=payload.mobile_number.strip(),
        session_token_hash=hashlib.sha256(raw_token.encode()).hexdigest(),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=2),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return CustomerSessionResponse(
        session_id=session.id,
        session_token=raw_token,
        name=session.name,
        expires_at=session.expires_at,
    )


@router.get("/public/customer-sessions/me", response_model=CustomerSessionMeResponse, tags=["customer-session"])
def get_customer_session_me(
    session: CustomerSession = Depends(get_current_customer_session),
    db: Session = Depends(get_db),
) -> CustomerSessionMeResponse:
    table = db.get(RestaurantTable, session.table_id) if session.table_id else None
    if table is None:
        raise AppException(status_code=401, detail="Customer session has no table context")
    branch = db.get(Branch, session.branch_id)
    restaurant = db.get(Restaurant, session.restaurant_id)
    if branch is None or restaurant is None:
        raise AppException(status_code=401, detail="Customer session ownership is invalid")
    return CustomerSessionMeResponse(
        session_id=session.id,
        name=session.name,
        mobile_number=session.mobile_number,
        restaurant_name=restaurant.name,
        restaurant_slug=restaurant.slug,
        branch_name=branch.name,
        branch_slug=branch.slug,
        table_number=table.table_number,
        expires_at=session.expires_at,
    )


@router.post("/customer/orders", response_model=OrderResponse, status_code=201, tags=["customer-orders"])
def create_customer_order(
    payload: OrderCreate,
    session: CustomerSession = Depends(get_current_customer_session),
    db: Session = Depends(get_db),
) -> OrderResponse:
    item_ids = [item.menu_item_id for item in payload.items]
    menu_items = db.scalars(select(MenuItem).where(MenuItem.id.in_(item_ids))).all()
    menu_by_id = {item.id: item for item in menu_items}
    if len(menu_by_id) != len(set(item_ids)):
        raise AppException(status_code=400, detail="One or more menu items were not found")

    order_items = []
    subtotal = 0
    for requested in payload.items:
        menu_item = menu_by_id[requested.menu_item_id]
        if menu_item.category.branch_id != session.branch_id:
            raise AppException(status_code=400, detail="Menu item does not belong to this branch")
        if not menu_item.is_available or not menu_item.category.is_published:
            raise AppException(status_code=400, detail=f"Menu item is unavailable: {menu_item.name}")
        line_total = menu_item.price * requested.quantity
        subtotal += line_total
        order_items.append(OrderItem(
            menu_item_id=menu_item.id,
            item_name_snapshot=menu_item.name,
            unit_price_snapshot=menu_item.price,
            quantity=requested.quantity,
            special_instruction=requested.special_instruction,
        ))

    order = Order(
        restaurant_id=session.restaurant_id,
        branch_id=session.branch_id,
        table_id=session.table_id,
        table_session_id=session.table_session_id,
        customer_session_id=session.id,
        subtotal=subtotal,
        total=subtotal,
        items=order_items,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return OrderResponse(
        id=order.id, status=order.status, restaurant_id=order.restaurant_id,
        branch_id=order.branch_id, table_id=order.table_id,
        subtotal=order.subtotal, total=order.total,
        items=[OrderItemResponse(
            menu_item_id=item.menu_item_id, item_name=item.item_name_snapshot,
            unit_price=item.unit_price_snapshot, quantity=item.quantity,
            line_total=item.unit_price_snapshot * item.quantity,
        ) for item in order.items],
    )


@router.get("/customer/table-sessions/current/bill", response_model=TableBillResponse, tags=["customer-billing"])
def get_current_table_bill(
    session: CustomerSession = Depends(get_current_customer_session),
    db: Session = Depends(get_db),
) -> TableBillResponse:
    if session.table_session_id is None:
        raise AppException(status_code=404, detail="No active table session found")
    table_session = db.get(TableSession, session.table_session_id)
    if table_session is None:
        raise AppException(status_code=404, detail="Table session not found")

    orders = db.scalars(select(Order).where(
        Order.table_session_id == table_session.id,
    ).order_by(Order.created_at, Order.id)).all()
    order_responses = [OrderResponse(
        id=order.id, status=order.status, restaurant_id=order.restaurant_id,
        branch_id=order.branch_id, table_id=order.table_id,
        subtotal=order.subtotal, total=order.total,
        items=[OrderItemResponse(
            menu_item_id=item.menu_item_id, item_name=item.item_name_snapshot,
            unit_price=item.unit_price_snapshot, quantity=item.quantity,
            line_total=item.unit_price_snapshot * item.quantity,
        ) for item in order.items],
    ) for order in orders]
    subtotal = sum((order.subtotal for order in orders), 0)
    return TableBillResponse(
        table_session_id=table_session.id,
        status=table_session.status,
        subtotal=subtotal,
        total=subtotal,
        order_count=len(orders),
        orders=order_responses,
    )


@router.get("/public/restaurants/{restaurant_slug}/branches/{branch_slug}/menu", response_model=PublicMenuResponse, tags=["public-menu"])
def get_public_menu(restaurant_slug: str, branch_slug: str, db: Session = Depends(get_db)) -> PublicMenuResponse:
    branch = db.scalar(
        select(Branch).join(Branch.restaurant).where(
            Restaurant.slug == restaurant_slug, Branch.slug == branch_slug,
            Restaurant.is_active.is_(True), Branch.is_active.is_(True),
        )
    )
    if branch is None:
        raise AppException(status_code=404, detail="Restaurant branch not found")

    categories = db.scalars(
        select(MenuCategory).where(
            MenuCategory.branch_id == branch.id, MenuCategory.is_published.is_(True)
        ).order_by(MenuCategory.sort_order, MenuCategory.name)
    ).all()
    return PublicMenuResponse(
        restaurant_name=branch.restaurant.name,
        branch_name=branch.name,
        categories=[
            {"id": category.id, "name": category.name, "slug": category.slug,
             "items": sorted((item for item in category.items if item.is_available), key=lambda item: (item.sort_order, item.name))}
            for category in categories
        ],
    )


@router.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/db", tags=["health"])
def database_health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise AppException(status_code=503, detail="Database is unavailable") from exc
    return {"status": "ok", "database": "connected"}
