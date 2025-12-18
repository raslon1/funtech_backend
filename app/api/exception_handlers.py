from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


async def integrity_error_handler(
    request: Request, exc: IntegrityError
) -> JSONResponse:
    """Обработчик ошибок целостности данных."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Data integrity violation"},
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Обработчик ошибок валидации запросов."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )


def setup_exception_handlers(app: FastAPI) -> None:
    """Настраивает обработчики исключений для приложения."""
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
