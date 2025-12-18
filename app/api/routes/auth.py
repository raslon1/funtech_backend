from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.config import Settings
from app.domain.repositories import UserRepository
from app.infrastructure.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from app.application.dtos.auth import RegisterRequest, TokenResponse
from app.application.dtos.user import UserRead

router = APIRouter(prefix="", tags=["auth"], route_class=DishkaRoute)


@router.post("/register/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    user_repo: FromDishka[UserRepository],
) -> UserRead:
    """Регистрирует нового пользователя."""
    existing = await user_repo.get_by_email(payload.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )
    hashed = get_password_hash(payload.password)
    user = await user_repo.create_user(payload.email, hashed)
    return UserRead.model_validate(user)


@router.post("/token/", response_model=TokenResponse)
async def login_for_access_token(
    user_repo: FromDishka[UserRepository],
    settings: FromDishka[Settings],
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> TokenResponse:
    """Выдает JWT токен для аутентификации (OAuth2 Password Flow)."""
    user = await user_repo.get_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    token, expires_at = create_access_token(
        {"sub": user.email},
        settings.secret_key,
        settings.algorithm,
        settings.access_token_expire_minutes,
    )
    return TokenResponse(access_token=token, expires_at=expires_at)
