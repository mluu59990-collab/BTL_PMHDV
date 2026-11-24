"""API dang nhap."""

from fastapi import APIRouter, Depends

from application.application.use_cases.accounts import dang_nhap as use_case
from application.domain.models.accounts.dang_nhap import LoginRequest
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures

router = APIRouter()


@router.post("/auth/login")
async def login(
    body: LoginRequest, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    return await use_case.login(
        body=body,
        session=session,
        password_hasher=identity.password_hasher,
        token_provider=identity.token_provider,
        access_minutes=identity.access_minutes,
    )
