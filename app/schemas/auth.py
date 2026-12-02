from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

UserRole = Literal["CUSTOMER", "ADMIN"]


class AccountDetails(BaseModel):
    email: EmailStr = Field(max_length=320)
    password: SecretStr = Field(min_length=15, max_length=128)

    model_config = ConfigDict(extra="forbid")


class RegisterRequest(AccountDetails):
    role: UserRole = Field(
        default="CUSTOMER",
        description="Selecting ADMIN requires an existing administrator's bearer token.",
    )


class CreateUserRequest(AccountDetails):
    role: UserRole


class LoginRequest(BaseModel):
    email: EmailStr = Field(max_length=320)
    password: SecretStr = Field(min_length=1, max_length=128)

    model_config = ConfigDict(extra="forbid")


class UserProfile(BaseModel):
    id: UUID
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)


class AccessToken(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
