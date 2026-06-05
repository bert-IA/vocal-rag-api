from pydantic import ConfigDict
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str
    google_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    embedding_model: str = "gemini-embedding-001"
    embedding_dimension: int = 3072
    secret_key: str
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["*"]
    service_token: Optional[str] = None
    model_config = ConfigDict(env_file=".env")


settings = Settings()
