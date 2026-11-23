"""Các cổng xác thực mà use case hồ sơ và phiên cần."""

from dataclasses import dataclass

from app.domain.ports.security import PasswordHasher, TokenProvider


@dataclass(frozen=True)
class IdentityServices:
    password_hasher: PasswordHasher
    token_provider: TokenProvider
    access_minutes: int
