from typing import AsyncGenerator

from dishka import Provider, Scope, provide
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domain.repositories import OrderRepository, UserRepository
from app.domain.services import OrderService
from app.infrastructure.repositories.order_repository import SqlAlchemyOrderRepository
from app.infrastructure.repositories.user_repository import SqlAlchemyUserRepository


class RequestProvider(Provider):
    """Провайдер для зависимостей уровня запроса."""

    scope = Scope.REQUEST

    @provide
    async def session(
        self, session_factory: async_sessionmaker[AsyncSession]
    ) -> AsyncGenerator[AsyncSession, None]:
        """Создает и предоставляет сессию базы данных для запроса."""
        async with session_factory() as session:
            yield session

    @provide
    def user_repository(self, session: AsyncSession) -> UserRepository:
        """Создает репозиторий пользователей."""
        return SqlAlchemyUserRepository(session)

    @provide
    def order_repository(self, session: AsyncSession) -> OrderRepository:
        """Создает репозиторий заказов."""
        return SqlAlchemyOrderRepository(session)

    @provide
    def order_service(
        self, order_repository: OrderRepository, redis: Redis
    ) -> OrderService:
        """Создает сервис заказов."""
        return OrderService(order_repository, redis)
