from collections.abc import Iterable

from dishka import Provider

from app.di.app_provider import AppProvider
from app.di.request_provider import RequestProvider


def make_providers() -> Iterable[Provider]:
    """Создает список всех провайдеров для DI контейнера."""
    return (
        AppProvider(),
        RequestProvider(),
    )
