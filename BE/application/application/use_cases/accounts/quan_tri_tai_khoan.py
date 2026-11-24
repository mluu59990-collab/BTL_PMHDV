"""UC04: Quản trị vai trò và trạng thái tài khoản."""

from collections.abc import Mapping
from typing import Any

from application.domain.models.accounts.quan_tri_tai_khoan import UserAccessUpdate
from application.domain.ngoai_le import ProcedureError, UseCaseError
from application.domain.ports.co_so_du_lieu import ProcedureSession


async def get_users(user: Mapping[str, Any], limit: int, offset: int, session: ProcedureSession):
    result = await session.call(
        "CALL sp_get_users_page(:limit,:offset)", {"limit": limit, "offset": offset}
    )
    return [dict(row) for row in result.mappings().all()]


async def update_user_access(
    user_id: int, body: UserAccessUpdate, actor: Mapping[str, Any], session: ProcedureSession
):
    try:
        result = await session.call(
            "CALL sp_update_user_access(:actor,:id,:role,:status)",
            {"actor": actor["id"], "id": user_id, "role": body.role, "status": body.status},
        )
        user = dict(result.mappings().one())
        await session.commit()
    except ProcedureError as exc:
        await session.rollback()
        if exc.details[0] == 1644:
            message = str(exc.details[1])
            status, detail = {
                "NOT_FOUND": (404, "Không tìm thấy tài khoản"),
                "LAST_ADMIN": (409, "Phải giữ ít nhất một ADMIN đang hoạt động"),
                "FORBIDDEN": (403, "Không có quyền quản lý tài khoản"),
            }.get(message, (409, "Không thể cập nhật tài khoản"))
            raise UseCaseError(status, detail) from None
        raise
    return user
