"""Use case dang nhap."""

from application.application.services.ma_truy_cap import token_response
from application.domain.models.accounts.dang_nhap import LoginRequest
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.bao_mat import PasswordHasher, TokenProvider
from application.domain.ports.co_so_du_lieu import ProcedureSession

DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$PAegmon5+AXpIt3dQSt6gA$rGVcJZERkqmKQVdTtKwz+IEY3AiIBU30VbCI0U21Dvc"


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
