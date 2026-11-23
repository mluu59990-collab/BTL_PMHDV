"""Tạo adapter xác thực và gắn vào các cổng application."""

from app.application.services.identity import IdentityServices
from app.infrastructure.config import Settings
from app.infrastructure.security.jwt_provider import JwtTokenProvider
from app.infrastructure.security.password import Argon2PasswordHasher


def create_identity(settings: Settings) -> IdentityServices:
    return IdentityServices(
        password_hasher=Argon2PasswordHasher(),
        token_provider=JwtTokenProvider(
            secret=settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
            access_minutes=settings.access_token_expire_minutes,
            refresh_days=settings.refresh_token_expire_days,
        ),
        access_minutes=settings.access_token_expire_minutes,
    )
