from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import List, Optional

from .entities import Order, User


class UserRepository(ABC):
    @abstractmethod
    async def create_user(self, email: str, hashed_password: str) -> User:
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        ...

    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        ...


class OrderRepository(ABC):
    @abstractmethod
    async def create_order(self, order: Order) -> Order:
        ...

    @abstractmethod
    async def get(self, order_id: uuid.UUID) -> Optional[Order]:
        ...

    @abstractmethod
    async def update_status(self, order_id: uuid.UUID, status: str) -> Optional[Order]:
        ...

    @abstractmethod
    async def list_by_user(self, user_id: int) -> List[Order]:
        ...
