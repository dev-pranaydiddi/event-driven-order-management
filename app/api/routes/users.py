from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import DatabaseSession, get_current_user, require_admin
from app.api.validation import PrivateInputRoute
from app.models.user import User
from app.schemas.auth import CreateUserRequest, UserProfile
from app.services.auth import EmailAlreadyRegistered, create_user

router = APIRouter(prefix="/users", tags=["users"], route_class=PrivateInputRoute)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
    responses={
        401: {"description": "Missing or invalid token"},
        403: {"description": "Admin access required"},
        409: {"description": "Email already registered"},
    },
)
def add_user(payload: CreateUserRequest, session: DatabaseSession) -> UserProfile:
    try:
        user = create_user(
            session, payload.email, payload.password.get_secret_value(), role=payload.role
        )
    except EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered") from None
    return UserProfile.model_validate(user)


@router.get("/me")
def get_my_profile(user: Annotated[User, Depends(get_current_user)]) -> UserProfile:
    return UserProfile.model_validate(user)
