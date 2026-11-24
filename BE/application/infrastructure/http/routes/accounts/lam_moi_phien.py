"""API lam moi phien."""

from fastapi import APIRouter, Depends

from application.application.use_cases.accounts import lam_moi_phien as use_case
from application.domain.models.accounts.lam_moi_phien import RefreshRequest
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures

router = APIRouter()


@router.post("/auth/refresh")
async def refresh_session(
    body: RefreshRequest, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    return await use_case.refresh_session(
        body=body,
        session=session,
        token_provider=identity.token_provider,
        access_minutes=identity.access_minutes,
    )
