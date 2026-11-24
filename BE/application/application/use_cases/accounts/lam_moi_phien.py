"""Use case lam moi phien."""

from application.application.services.ma_truy_cap import token_response
from application.domain.hang_so import TokenType
from application.domain.models.accounts.lam_moi_phien import RefreshRequest
from application.domain.ngoai_le import (
    AuthenticationError,
    ProcedureError,
    UseCaseError,
)
from application.domain.ports.bao_mat import TokenProvider
from application.domain.ports.co_so_du_lieu import ProcedureSession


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
