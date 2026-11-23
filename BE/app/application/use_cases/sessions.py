"""UC02: Đăng ký, đăng nhập, làm mới và kết thúc phiên."""

from app.domain.enums import TokenType
from app.domain.exceptions import (
    AuthenticationError,
    ProcedureError,
    ProcedureIntegrityError,
    UseCaseError,
)
from app.domain.models.sessions import LoginRequest, RefreshRequest, RegisterRequest
from app.domain.ports.database import ProcedureSession
from app.domain.ports.security import PasswordHasher, TokenProvider

DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$PAegmon5+AXpIt3dQSt6gA$rGVcJZERkqmKQVdTtKwz+IEY3AiIBU30VbCI0U21Dvc"


def token_response(user, refresh, token_provider: TokenProvider, access_minutes: int):
    access = token_provider.create_access_token(user_id=user["id"], role=user["role"])
    return {
        "access_token": access.token,
        "refresh_token": refresh.token,
        "token_type": "bearer",
        "expires_in": access_minutes * 60,
        "user": {key: user[key] for key in ("id", "username", "full_name", "role")},
    }


async def register(
    body: RegisterRequest, session: ProcedureSession, password_hasher: PasswordHasher
):
    hashed = await password_hasher.hash(body.password)
    try:
        result = await session.call(
            "CALL sp_register_user(:username,:email,:full_name,:phone,:password_hash)",
            {
                "username": body.username,
                "email": str(body.email) if body.email else None,
                "full_name": body.full_name,
                "phone": body.phone,
                "password_hash": hashed,
            },
        )
        user = dict(result.mappings().one())
        await session.commit()
    except ProcedureIntegrityError as exc:
        await session.rollback()
        if exc.details[0] == 1062:
            raise UseCaseError(409, "Tên đăng nhập hoặc email đã tồn tại") from None
        raise
    return user


async def login(
    body: LoginRequest,
    session: ProcedureSession,
    password_hasher: PasswordHasher,
    token_provider: TokenProvider,
    access_minutes: int,
):
    result = await session.call(
        "CALL sp_get_user_for_login(:username)", {"username": body.username}
    )
    user = result.mappings().first()
    valid = await password_hasher.verify(
        body.password, user["password_hash"] if user else DUMMY_HASH
    )
    if user is None or not valid:
        raise UseCaseError(401, "Sai tên đăng nhập hoặc mật khẩu")
    if user["status"] != "ACTIVE":
        raise UseCaseError(403, "Tài khoản không hoạt động")
    refresh = token_provider.create_refresh_token(user_id=user["id"])
    try:
        result = await session.call(
            "CALL sp_create_session(:user_id,:jti,:expires,:password_hash)",
            {
                "user_id": user["id"],
                "jti": refresh.jti,
                "password_hash": user["password_hash"],
                "expires": refresh.expires_at.replace(tzinfo=None),
            },
        )
        user = dict(result.mappings().one())
        await session.commit()
    except ProcedureError as exc:
        await session.rollback()
        if exc.details[0] == 1644:
            if exc.details[1] == "PASSWORD_CHANGED":
                raise UseCaseError(401, "Sai tên đăng nhập hoặc mật khẩu") from None
            raise UseCaseError(403, "Tài khoản không hoạt động") from None
        raise
    return token_response(user, refresh, token_provider, access_minutes)


async def refresh_session(
    body: RefreshRequest,
    session: ProcedureSession,
    token_provider: TokenProvider,
    access_minutes: int,
):
    try:
        payload = token_provider.decode(body.refresh_token, expected_type=TokenType.REFRESH)
    except AuthenticationError:
        raise UseCaseError(401, "Refresh token không hợp lệ hoặc đã hết hạn") from None
    new_token = token_provider.create_refresh_token(user_id=payload.user_id)
    try:
        result = await session.call(
            "CALL sp_rotate_refresh(:user_id,:old_jti,:new_jti,:expires)",
            {
                "user_id": payload.user_id,
                "old_jti": payload.jti,
                "new_jti": new_token.jti,
                "expires": new_token.expires_at.replace(tzinfo=None),
            },
        )
        user = dict(result.mappings().one())
        await session.commit()
    except ProcedureError as exc:
        await session.rollback()
        if exc.details[0] == 1644:
            raise UseCaseError(401, "Refresh token không còn hiệu lực") from None
        raise
    return token_response(user, new_token, token_provider, access_minutes)


async def logout(body: RefreshRequest, session: ProcedureSession, token_provider: TokenProvider):
    try:
        payload = token_provider.decode(body.refresh_token, expected_type=TokenType.REFRESH)
    except AuthenticationError:
        return
    await session.call(
        "CALL sp_logout_session(:user_id,:jti)",
        {"user_id": payload.user_id, "jti": payload.jti},
    )
    await session.commit()
    return
