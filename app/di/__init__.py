from dishka import AsyncContainer, make_async_container

from app.di.providers import make_providers


def create_container() -> AsyncContainer:
    """Создает DI контейнер со всеми провайдерами."""
    return make_async_container(*make_providers())


__all__ = ["create_container"]
