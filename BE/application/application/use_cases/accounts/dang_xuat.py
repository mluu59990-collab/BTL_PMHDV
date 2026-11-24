"""Use case dang xuat."""

from application.domain.hang_so import TokenType
from application.domain.models.accounts.lam_moi_phien import RefreshRequest
from application.domain.ngoai_le import (
    AuthenticationError,
)
from application.domain.ports.bao_mat import TokenProvider
from application.domain.ports.co_so_du_lieu import ProcedureSession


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
