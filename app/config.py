from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite+aiosqlite:///./monitoring.db"

    # NATS
    nats_url: str = "nats://localhost:4222"
    nats_channel: str = "devices.updates"

    # Background task
    task_interval_seconds: int = 60  # Запуск каждые 60 секунд

    # Monitoring
    default_timeout: float = 5.0  # Таймаут для HTTP запросов в секундах

    # API
    api_title: str = "Network Devices Monitoring API"
    api_version: str = "1.0.0"

    class Config:
        env_file = "../.env"


settings = Settings()






