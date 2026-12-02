from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from uuid import UUID

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError

password_hash = PasswordHash.recommended()
dummy_password_hash = password_hash.hash(token_urlsafe(32))
JWT_ALGORITHM = "HS256"


def verify_password(password: str, stored_hash: str | None) -> bool:
    if stored_hash is None:
        password_hash.verify(password, dummy_password_hash)
        return False

    try:
        return password_hash.verify(password, stored_hash)
    except (HashVerificationError, UnknownHashError):
        password_hash.verify(password, dummy_password_hash)
        return False


def create_access_token(user_id: UUID, secret: str) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=30)},
        secret,
        algorithm=JWT_ALGORITHM,
    )


def read_access_token_subject(token: str, secret: str) -> UUID:
    claims = jwt.decode(
        token,
        secret,
        algorithms=[JWT_ALGORITHM],
        options={"require": ["sub", "iat", "exp"]},
    )
    return UUID(claims["sub"])
