from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PublicMenuItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    price: Decimal
    image_url: Optional[str] = None
    is_vegetarian: bool


class PublicMenuCategory(BaseModel):
    id: UUID
    name: str
    slug: str
    items: List[PublicMenuItem]


class PublicMenuResponse(BaseModel):
    restaurant_name: str
    branch_name: str
    categories: List[PublicMenuCategory]
