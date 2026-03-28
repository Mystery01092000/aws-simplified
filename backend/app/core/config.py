from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "CloudForge"
    environment: str = "development"

    # Auth
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    # Database
    database_url: str
    database_url_sync: str

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # AWS
    aws_default_region: str = "us-east-1"

    # Terraform
    terraform_workspaces_dir: str = "/app/terraform/workspaces"
    terraform_bin: str = "terraform"
    # Optional: global fallback state bucket/table (used if role doesn't have its own)
    terraform_state_bucket: str = ""
    terraform_lock_table: str = ""

    # CORS
    allowed_origins: str = "http://localhost:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
