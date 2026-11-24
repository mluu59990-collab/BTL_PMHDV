"""Tạo phản hồi token dùng chung cho đăng nhập và làm mới phiên."""

from application.domain.ports.bao_mat import TokenProvider


def token_response(user, refresh, token_provider: TokenProvider, access_minutes: int):
    access = token_provider.create_access_token(user_id=user["id"], role=user["role"])
    return {
        "access_token": access.token,
        "refresh_token": refresh.token,
        "token_type": "bearer",
        "expires_in": access_minutes * 60,
        "user": {key: user[key] for key in ("id", "username", "full_name", "role")},
    }
