from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    app_name: str = "SupportIQ API"
    app_env: str = "development"
    app_debug: bool = False
    app_root_path: str = ""

    frontend_origins: str = (
    "http://127.0.0.1:5173,"
    "http://localhost:5173"
)

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306

    mysql_database: str
    mysql_test_database: str = "supportiq_test"

    mysql_user: str
    mysql_password: str

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def active_mysql_database(self) -> str:
        if self.app_env.lower() == "test":
            return self.mysql_test_database

        return self.mysql_database

    @property
    def database_url(self) -> str:
        encoded_user = quote_plus(self.mysql_user)

        encoded_password = quote_plus(self.mysql_password)

        return (
            f"mysql+pymysql://"
            f"{encoded_user}:"
            f"{encoded_password}@"
            f"{self.mysql_host}:"
            f"{self.mysql_port}/"
            f"{self.active_mysql_database}"
            "?charset=utf8mb4"
        )
    
    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.frontend_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
