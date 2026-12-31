from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Reads values from environment variables, or from .env if they are not set."""

    model_config = SettingsConfigDict(env_file=".env")
    database_url: str
    # Only the tests need this one, so the app can start without it.
    test_database_url: str | None = None
    # Signs the login tokens. Anyone who has it can log in as anyone.
    token_secret_key: SecretStr = Field(min_length=32)
    token_minutes: int = 30
    anthropic_api_key: SecretStr | None = None


settings = Settings()
