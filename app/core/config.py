from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Event-Driven Order Management API"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False
    jwt_secret: SecretStr | None = Field(default=None, min_length=32)
    database_url: str = (
        "postgresql+psycopg://order_app:order_app@localhost:55432/order_management"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="ORDER_APP_",
        extra="ignore",
        hide_input_in_errors=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

