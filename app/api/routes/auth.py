from fastapi import APIRouter, HTTPException, Response, status

from app.api.dependencies import BearerCredentials, DatabaseSession, get_current_user, require_admin
from app.api.validation import PrivateInputRoute
from app.core.config import get_settings
from app.core.security import create_access_token
from app.schemas.auth import AccessToken, LoginRequest, RegisterRequest, UserProfile
from app.services.auth import EmailAlreadyRegistered, authenticate_user, create_user


router = APIRouter(prefix="/auth", tags=["auth"], route_class=PrivateInputRoute)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    openapi_extra={"security": [{}]},
    responses={
        401: {"description": "Admin registration requires a valid bearer token"},
        403: {"description": "Only an admin can register an admin account"},
        409: {"description": "Email already registered"},
    },
)
def register(
    payload: RegisterRequest, session: DatabaseSession, credentials: BearerCredentials
) -> UserProfile:
    if payload.role == "ADMIN":
        require_admin(get_current_user(credentials, session))

    try:
        user = create_user(
            session, payload.email, payload.password.get_secret_value(), role=payload.role
        )
    except EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered") from None
    return UserProfile.model_validate(user)


@router.post("/login")
def login(payload: LoginRequest, response: Response, session: DatabaseSession) -> AccessToken:
    secret = get_settings().jwt_secret
    if secret is None:
        raise HTTPException(status_code=503, detail="Login is not configured")

    user = authenticate_user(session, payload.email, payload.password.get_secret_value())
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    response.headers["Cache-Control"] = "no-store"
    return AccessToken(access_token=create_access_token(user.id, secret.get_secret_value()))
