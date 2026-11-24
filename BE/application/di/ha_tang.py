"""Tạo adapter xác thực và gắn vào các cổng application."""

from application.application.services.danh_tinh import IdentityServices
from application.infrastructure.cau_hinh import Settings
from application.infrastructure.security.ma_jwt import JwtTokenProvider
from application.infrastructure.security.mat_khau import Argon2PasswordHasher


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
