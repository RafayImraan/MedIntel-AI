from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MedIntel AI"
    api_prefix: str = "/api/v1"
    debug: bool = False

    database_url: str = "postgresql+psycopg2://medintel:medintel@db:5432/medintel"
    upload_dir: str = "./uploads"
    model_dir: str = "./models"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", protected_namespaces=("settings_",))


@lru_cache
def get_settings() -> Settings:
    return Settings()

