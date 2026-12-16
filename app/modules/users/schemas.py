from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CustomerSessionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    mobile_number: str = Field(min_length=7, max_length=20, pattern=r"^[0-9+() -]+$")
    table_number: str = Field(min_length=1, max_length=20)


class CustomerSessionResponse(BaseModel):
    session_id: UUID
    session_token: str
    name: str
    expires_at: datetime


class CustomerSessionMeResponse(BaseModel):
    session_id: UUID
    name: str
    mobile_number: str
    restaurant_name: str
    restaurant_slug: str
    branch_name: str
    branch_slug: str
    table_number: str
    expires_at: datetime
