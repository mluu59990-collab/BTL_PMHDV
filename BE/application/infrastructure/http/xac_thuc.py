"""Phụ thuộc xác thực và phân quyền dùng chung cho các use case."""

from fastapi import Depends, HTTPException, Request

from application.domain.hang_so import TokenType
from application.domain.ngoai_le import AuthenticationError
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures


async def current_user(
    request: Request, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    try:
        if scheme.lower() != "bearer" or not token:
            raise AuthenticationError("Thiếu token")
        payload = identity.token_provider.decode(token, expected_type=TokenType.ACCESS)
    except AuthenticationError:
        raise HTTPException(
            401, "Token không hợp lệ hoặc đã hết hạn", headers={"WWW-Authenticate": "Bearer"}
        ) from None
    result = await session.call("CALL sp_get_auth_user(:user_id)", {"user_id": payload.user_id})
    user = result.mappings().first()
    if (
        user is None
        or user["status"] != "ACTIVE"
        or user["role"] not in {"ADMIN", "MANAGER", "SALE"}
    ):
        raise HTTPException(403, "Tài khoản không hoạt động")
    return user


def require_roles(*roles):
    async def check_role(user=Depends(current_user)):
        if user["role"] not in roles:
            raise HTTPException(403, "Không có quyền thực hiện chức năng này")
        return user

    return check_role
