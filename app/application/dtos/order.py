from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.domain.entities import OrderStatus


class OrderCreate(BaseModel):
    items: List[Dict[str, Any]]
    total_price: float = Field(gt=0)


class OrderRead(BaseModel):
    id: uuid.UUID
    user_id: int
    items: List[Dict[str, Any]]
    total_price: float
    status: OrderStatus
    created_at: datetime

    class Config:
        from_attributes = True


class OrderUpdateStatus(BaseModel):
    status: OrderStatus


class OrdersByUser(BaseModel):
    orders: List[OrderRead]
    count: int
