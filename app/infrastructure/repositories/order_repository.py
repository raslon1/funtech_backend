import uuid
from typing import List, Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Order, OrderStatus
from app.domain.repositories import OrderRepository
from app.infrastructure.db import OrderModel


class SqlAlchemyOrderRepository(OrderRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(self, order: Order) -> Order:
        model = OrderModel(
            id=order.id,
            user_id=order.user_id,
            items=order.items,
            total_price=order.total_price,
            status=order.status,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return Order(
            id=model.id,
            user_id=model.user_id,
            items=model.items,
            total_price=model.total_price,
            status=model.status,
            created_at=model.created_at,
        )

    async def get(self, order_id: uuid.UUID) -> Optional[Order]:
        result = await self.session.execute(
            select(OrderModel).where(OrderModel.id == order_id)
        )
        model = result.scalars().first()
        if not model:
            return None
        return Order(
            id=model.id,
            user_id=model.user_id,
            items=model.items,
            total_price=model.total_price,
            status=model.status,
            created_at=model.created_at,
        )

    async def update_status(self, order_id: uuid.UUID, status: str) -> Optional[Order]:
        await self.session.execute(
            update(OrderModel)
            .where(OrderModel.id == order_id)
            .values(status=OrderStatus(status))
        )
        await self.session.commit()
        return await self.get(order_id)

    async def list_by_user(self, user_id: int) -> List[Order]:
        result = await self.session.execute(
            select(OrderModel).where(OrderModel.user_id == user_id)
        )
        models = result.scalars().all()
        return [
            Order(
                id=order.id,
                user_id=order.user_id,
                items=order.items,
                total_price=order.total_price,
                status=order.status,
                created_at=order.created_at,
            )
            for order in models
        ]
