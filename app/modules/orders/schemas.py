from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class OrderItemCreate(BaseModel):
    menu_item_id: UUID
    quantity: int = Field(ge=1, le=50)
    special_instruction: Optional[str] = Field(default=None, max_length=500)


class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(min_length=1, max_length=50)


class OrderItemResponse(BaseModel):
    menu_item_id: UUID
    item_name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal


class OrderResponse(BaseModel):
    id: UUID
    status: str
    restaurant_id: UUID
    branch_id: UUID
    table_id: Optional[UUID]
    subtotal: Decimal
    total: Decimal
    items: List[OrderItemResponse]


class TableBillResponse(BaseModel):
    table_session_id: UUID
    status: str
    subtotal: Decimal
    total: Decimal
    order_count: int
    orders: List[OrderResponse]
