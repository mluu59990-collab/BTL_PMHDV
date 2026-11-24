"""API dang xuat."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from application.application.use_cases.accounts import dang_xuat as use_case
from application.domain.models.accounts.lam_moi_phien import RefreshRequest
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures

router = APIRouter()


@router.post("/auth/logout", status_code=204)
async def logout(
    body: RefreshRequest, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    await use_case.logout(body=body, session=session, token_provider=identity.token_provider)
    return Response(status_code=204)
