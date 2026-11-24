"""UC04: Quản trị vai trò và trạng thái tài khoản."""

from fastapi import APIRouter, Depends, Query

from application.application.use_cases.accounts import quan_tri_tai_khoan as use_case
from application.domain.models.accounts.quan_tri_tai_khoan import UserAccessUpdate
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import get_procedures
from application.infrastructure.http.xac_thuc import require_roles

router = APIRouter()


@router.get("/users")
async def get_users(
    user=Depends(require_roles("ADMIN", "MANAGER")),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2147483647),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.get_users(user=user, limit=limit, offset=offset, session=session)


@router.patch("/users/{user_id}/access")
async def update_user_access(
    user_id: int,
    body: UserAccessUpdate,
    actor=Depends(require_roles("ADMIN", "MANAGER")),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.update_user_access(
        user_id=user_id, body=body, actor=actor, session=session
    )
