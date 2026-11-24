"""Các cổng xác thực mà use case hồ sơ và phiên cần."""

from dataclasses import dataclass

from application.domain.ports.bao_mat import PasswordHasher, TokenProvider


@dataclass(frozen=True)
class IdentityServices:
    password_hasher: PasswordHasher
    token_provider: TokenProvider
    access_minutes: int
