from __future__ import annotations

import datetime as dt
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELED = "CANCELED"


@dataclass
class User:
    id: int
    email: str
    hashed_password: str
    created_at: dt.datetime


@dataclass
class Order:
    user_id: int
    items: List[Dict[str, Any]]
    total_price: float
    status: OrderStatus = OrderStatus.PENDING
    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: dt.datetime = field(default_factory=dt.datetime.utcnow)
