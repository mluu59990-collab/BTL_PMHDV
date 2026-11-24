"""API dang ky."""

from fastapi import APIRouter, Depends

from application.application.use_cases.accounts import dang_ky as use_case
from application.domain.models.accounts.dang_ky import RegisterRequest
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures
from application.infrastructure.http.xac_thuc import require_roles

router = APIRouter()


@router.post("/auth/register", status_code=201)
async def register(
    body: RegisterRequest,
    identity: Identity,
    actor=Depends(require_roles("ADMIN", "MANAGER")),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.register(
        body=body, session=session, password_hasher=identity.password_hasher
    )
