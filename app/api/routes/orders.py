import uuid

from aiokafka import AIOKafkaProducer
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user
from app.config import Settings
from app.domain.entities import User
from app.domain.services import OrderService
from app.infrastructure.kafka import publish_order
from app.application.dtos.order import (
    OrderCreate,
    OrderRead,
    OrderUpdateStatus,
    OrdersByUser,
)

router = APIRouter(prefix="/orders", tags=["orders"], route_class=DishkaRoute)


@router.post("/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreate,
    order_service: FromDishka[OrderService],
    producer: FromDishka[AIOKafkaProducer],
    settings: FromDishka[Settings],
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    """Создает новый заказ."""
    order = await order_service.create_order(current_user.id, payload)
    await publish_order(
        producer,
        settings.kafka_topic,
        {"order_id": str(order.id), "user_id": current_user.id},
    )
    return order


@router.get("/{order_id}/", response_model=OrderRead)
async def get_order(
    order_id: uuid.UUID,
    order_service: FromDishka[OrderService],
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    """Получает заказ по ID."""
    order = await order_service.get_order(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )
    return order


@router.patch("/{order_id}/", response_model=OrderRead)
async def update_order_status(
    order_id: uuid.UUID,
    payload: OrderUpdateStatus,
    order_service: FromDishka[OrderService],
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    """Обновляет статус заказа."""
    order = await order_service.get_order(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )
    updated = await order_service.update_status(order_id, payload.status)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    return updated


@router.get("/user/{user_id}/", response_model=OrdersByUser)
async def get_orders_by_user(
    user_id: int,
    order_service: FromDishka[OrderService],
    current_user: User = Depends(get_current_user),
) -> OrdersByUser:
    """Получает список заказов пользователя."""
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )
    orders = await order_service.list_by_user(user_id)
    return OrdersByUser(orders=orders, count=len(orders))
