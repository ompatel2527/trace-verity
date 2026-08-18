from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db
from app.models.user import User
from app.services.users import UserService

DbSession = Annotated[Session, Depends(get_db)]


def require_current_user(
    db: DbSession,
    user_email_header: Annotated[
        str | None,
        Header(alias="X-TraceVerity-User-Email"),
    ] = None,
    user_name_header: Annotated[
        str | None,
        Header(alias="X-TraceVerity-User-Name"),
    ] = None,
    user_email_query: Annotated[str | None, Query(alias="user_email")] = None,
) -> User:
    email = (user_email_header or user_email_query or settings.demo_user_email).strip().lower()
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid TraceVerity user email is required.",
        )
    return UserService(db).get_or_create_by_email(email=email, name=user_name_header)
