"""配置：从 .env 读取数据库、JWT、跨域等配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_env: str = "dev"
    database_url: str = (
        "mysql+pymysql://root:password@127.0.0.1:3306/traffic_query?charset=utf8mb4"
    )
    jwt_secret: str = "change-me-in-production"
    jwt_expire_minutes: int = 120
    cors_origins: str = "http://localhost:5173"


settings = Settings()
