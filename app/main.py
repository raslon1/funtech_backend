from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api.exception_handlers import setup_exception_handlers
from app.api.routes import auth, orders
from app.config import get_settings
from app.di import create_container
from app.infrastructure.logging import logger

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения."""
    logger.info("Starting application...")
    yield
    logger.info("Shutting down application...")


def include_routers(application: FastAPI) -> None:
    """Подключает роутеры к приложению."""
    application.include_router(auth.router)
    application.include_router(orders.router)


def setup_middleware(application: FastAPI) -> None:
    """Настраивает middleware для приложения."""
    application.state.limiter = limiter
    application.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    application.add_middleware(SlowAPIMiddleware)

    origins = ["http://localhost", "http://localhost:3000"]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def create_fastapi_app() -> FastAPI:
    """Создает и настраивает FastAPI приложение."""
    application = FastAPI(
        title="Order Service",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    include_routers(application)
    setup_middleware(application)
    setup_exception_handlers(application)

    container = create_container()
    setup_dishka(container, application)

    return application


app = create_fastapi_app()


@app.get("/health")
async def health():
    """Health check endpoint."""
    logger.info("Health check requested")
    return {"status": "ok"}
