"""UC04: Quản trị vai trò và trạng thái tài khoản."""

from fastapi import APIRouter, Depends, Query

from app.application.use_cases import user_admin as use_case
from app.domain.models.user_admin import UserAccessUpdate
from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.auth import require_roles
from app.infrastructure.http.dependencies import get_procedures

router = APIRouter()


@router.get("/users")
async def get_users(
    user=Depends(require_roles("ADMIN")),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=2147483647),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.get_users(user=user, limit=limit, offset=offset, session=session)


@router.patch("/users/{user_id}/access")
async def update_user_access(
    user_id: int,
    body: UserAccessUpdate,
    actor=Depends(require_roles("ADMIN")),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.update_user_access(
        user_id=user_id, body=body, actor=actor, session=session
    )
