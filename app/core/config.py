from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", case_sensitive=False, extra="ignore"
    )
    database_url: str
    secret_key: str = Field(min_length=32)
    access_token_expires_minutes: int = Field(gt=0, le=60)
    redis_url: str


settings = Settings()
