from typing import AsyncGenerator

from aiokafka import AIOKafkaProducer
from dishka import Provider, Scope, provide
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.config import Settings, get_settings
from app.infrastructure.cache import make_redis_client
from app.infrastructure.db import make_engine, make_session_factory
from app.infrastructure.kafka import make_producer


class AppProvider(Provider):
    """Провайдер для зависимостей уровня приложения."""

    scope = Scope.APP

    @provide
    def settings(self) -> Settings:
        """Предоставляет настройки приложения."""
        return get_settings()

    @provide
    def engine(self, settings: Settings) -> AsyncEngine:
        """Создает и предоставляет SQLAlchemy async engine."""
        url = (
            f"postgresql+asyncpg://{settings.postgres_user}:{settings.postgres_password}"
            f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
        )
        return make_engine(url)

    @provide
    def session_factory(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        """Создает фабрику сессий SQLAlchemy."""
        return make_session_factory(engine)

    @provide
    async def redis(self, settings: Settings) -> AsyncGenerator[Redis, None]:
        """Создает и предоставляет Redis клиент."""
        client = make_redis_client(
            settings.redis_host, settings.redis_port, settings.redis_db
        )
        try:
            yield client
        finally:
            await client.close()

    @provide
    async def kafka_producer(
        self, settings: Settings
    ) -> AsyncGenerator[AIOKafkaProducer, None]:
        """Создает и предоставляет Kafka producer."""
        producer = await make_producer(settings.kafka_broker)
        try:
            yield producer
        finally:
            await producer.stop()
