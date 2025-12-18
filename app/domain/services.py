import json
import uuid
from datetime import datetime
from typing import List, Optional

from redis.asyncio import Redis

from app.domain.entities import Order, OrderStatus
from app.domain.repositories import OrderRepository
from app.infrastructure.cache import get_order_cache, set_order_cache
from app.application.dtos.order import OrderCreate


class OrderService:
    """Сервис для работы с заказами."""

    def __init__(self, repo: OrderRepository, redis: Redis) -> None:
        """Инициализирует сервис заказов.

        Args:
            repo: Репозиторий заказов
            redis: Redis клиент для кеширования
        """
        self.repo = repo
        self.redis = redis

    async def create_order(self, user_id: int, payload: OrderCreate) -> Order:
        order = Order(
            user_id=user_id, items=payload.items, total_price=payload.total_price
        )
        saved = await self.repo.create_order(order)
        await set_order_cache(
            self.redis,
            str(saved.id),
            json.dumps(
                {
                    "id": str(saved.id),
                    "user_id": saved.user_id,
                    "items": saved.items,
                    "total_price": saved.total_price,
                    "status": saved.status.value,
                    "created_at": saved.created_at.isoformat(),
                }
            ),
        )
        return saved

    async def get_order(self, order_id: uuid.UUID) -> Optional[Order]:
        cached = await get_order_cache(self.redis, str(order_id))
        if cached:
            data = json.loads(cached)
            return Order(
                id=uuid.UUID(data["id"]),
                user_id=data["user_id"],
                items=data["items"],
                total_price=data["total_price"],
                status=OrderStatus(data["status"]),
                created_at=datetime.fromisoformat(data["created_at"]),
            )
        order = await self.repo.get(order_id)
        if order:
            await set_order_cache(
                self.redis,
                str(order_id),
                json.dumps(
                    {
                        "id": str(order.id),
                        "user_id": order.user_id,
                        "items": order.items,
                        "total_price": order.total_price,
                        "status": order.status.value,
                        "created_at": order.created_at.isoformat(),
                    }
                ),
            )
        return order

    async def update_status(
        self, order_id: uuid.UUID, status: OrderStatus
    ) -> Optional[Order]:
        order = await self.repo.update_status(order_id, status.value)
        if order:
            await set_order_cache(
                self.redis,
                str(order_id),
                json.dumps(
                    {
                        "id": str(order.id),
                        "user_id": order.user_id,
                        "items": order.items,
                        "total_price": order.total_price,
                        "status": order.status.value,
                        "created_at": order.created_at.isoformat(),
                    }
                ),
            )
        return order

    async def list_by_user(self, user_id: int) -> List[Order]:
        return await self.repo.list_by_user(user_id)
