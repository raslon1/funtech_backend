from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "local"
    app_debug: bool = True

    postgres_user: str = "orders_user"
    postgres_password: str = "orders_password"
    postgres_db: str = "orders_db"
    postgres_host: str = "db"
    postgres_port: int = 5432

    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    kafka_broker: str = "kafka:9092"
    kafka_topic: str = "new_order"

    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"

    secret_key: str = "changeme"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    rate_limit: str = "5/minute"

    class Config:
        env_prefix = ""
        case_sensitive = False
        env_file = ".env"  # Check .env.local first, then .env
        env_file_encoding = "utf-8"
        extra = "ignore"  # Игнорировать дополнительные поля из env


def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
