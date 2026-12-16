import hashlib
from datetime import datetime, timezone

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.database.session import get_db
from app.modules.tables.models import RestaurantTable
from app.modules.users.models import CustomerSession

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_customer_session(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> CustomerSession:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AppException(status_code=401, detail="Customer session token is required")

    token_hash = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    session = db.scalar(select(CustomerSession).where(
        CustomerSession.session_token_hash == token_hash,
        CustomerSession.is_active.is_(True),
        CustomerSession.expires_at > datetime.now(timezone.utc),
    ))
    if session is None:
        raise AppException(status_code=401, detail="Customer session is invalid or expired")
    return session


def get_current_customer_table(
    session: CustomerSession = Depends(get_current_customer_session),
    db: Session = Depends(get_db),
) -> RestaurantTable:
    if session.table_id is None:
        raise AppException(status_code=401, detail="Customer session has no table context")
    table = db.get(RestaurantTable, session.table_id)
    if table is None or not table.is_active:
        raise AppException(status_code=401, detail="Customer table is no longer active")
    return table
