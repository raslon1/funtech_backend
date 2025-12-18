from dishka.integrations.fastapi import FromDishka, inject
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.config import Settings
from app.domain.entities import User
from app.domain.repositories import UserRepository
from app.infrastructure.security import decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token/")


@inject
async def get_current_user(
    settings: FromDishka[Settings],
    user_repo: FromDishka[UserRepository],
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token, settings.secret_key, settings.algorithm)
    if not payload or "sub" not in payload:
        raise credentials_exception
    email = payload.get("sub")
    user = await user_repo.get_by_email(email)
    if not user:
        raise credentials_exception
    return user
