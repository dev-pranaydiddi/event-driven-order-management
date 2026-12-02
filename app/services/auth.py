from psycopg.errors import UniqueViolation
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import password_hash, verify_password
from app.models.user import User
from app.schemas.auth import UserRole


class EmailAlreadyRegistered(Exception):
    """An account already uses this email address."""


def create_admin(session: Session, email: str, password: str) -> User:
    return create_user(session, email, password, role="ADMIN")


def create_user(session: Session, email: str, password: str, *, role: UserRole) -> User:
    user = User(email=email, password_hash=password_hash.hash(password), role=role)
    try:
        session.add(user)
        session.flush()
        session.refresh(user)
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        if (
            isinstance(exc.orig, UniqueViolation)
            and exc.orig.diag.constraint_name == "uq_users_email_lower"
        ):
            raise EmailAlreadyRegistered from exc
        raise
    return user


def authenticate_user(session: Session, email: str, password: str) -> User | None:
    user = session.scalar(select(User).where(func.lower(User.email) == func.lower(email)))
    stored_hash = user.password_hash if user and user.is_active else None
    if verify_password(password, stored_hash):
        return user
    return None

