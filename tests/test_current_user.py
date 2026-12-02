from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy.orm import Session

from app.api import dependencies
from app.core.security import create_access_token
from app.db.session import get_db_session
from app.main import create_app
from app.models.user import User

TEST_SECRET = "profile-tests-only-signing-key-000001"


@pytest.fixture
def profile_api(monkeypatch):
    monkeypatch.setattr(dependencies.get_settings(), "jwt_secret", SecretStr(TEST_SECRET))
    user = User(id=uuid4(), email="customer@example.com", role="CUSTOMER", is_active=True)
    session = Mock(spec=Session)
    session.get.return_value = user
    app = create_app()
    app.dependency_overrides[get_db_session] = lambda: session
    with TestClient(app) as client:
        yield client, session, user


def test_profile_returns_the_user_identified_by_the_token(profile_api):
    client, session, user = profile_api
    token = create_access_token(user.id, TEST_SECRET)
    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json() == {"id": str(user.id), "email": user.email, "role": "CUSTOMER"}
    session.get.assert_called_once_with(User, user.id)


@pytest.mark.parametrize("failure", ["missing", "invalid", "expired", "missing_exp"])
def test_bad_tokens_are_rejected_before_database_lookup(profile_api, failure):
    client, session, user = profile_api
    now = datetime.now(UTC)
    claims = {"sub": str(user.id), "iat": now - timedelta(minutes=5)}
    if failure == "expired":
        claims["exp"] = now - timedelta(minutes=1)
    headers = {}
    if failure != "missing":
        token = (
            "not-a-token"
            if failure == "invalid"
            else jwt.encode(claims, TEST_SECRET, algorithm="HS256")
        )
        headers["Authorization"] = f"Bearer {token}"

    response = client.get("/users/me", headers=headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    session.get.assert_not_called()


@pytest.mark.parametrize("account_exists", [True, False])
def test_token_stops_working_when_account_is_inactive_or_missing(profile_api, account_exists):
    client, session, user = profile_api
    user.is_active = False
    session.get.return_value = user if account_exists else None
    token = create_access_token(user.id, TEST_SECRET)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
