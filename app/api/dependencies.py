from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import read_access_token_subject
from app.db.session import get_db_session
from app.models.user import User

DatabaseSession = Annotated[Session, Depends(get_db_session)]
bearer_scheme = HTTPBearer(bearerFormat="JWT", auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]


def get_current_user(
    credentials: BearerCredentials,
    session: DatabaseSession,
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    secret = get_settings().jwt_secret
    if secret is None:
        raise HTTPException(status_code=503, detail="Authentication is not configured")

    try:
        user_id = read_access_token_subject(credentials.credentials, secret.get_secret_value())
    except (InvalidTokenError, TypeError, ValueError):
        raise unauthorized from None

    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
