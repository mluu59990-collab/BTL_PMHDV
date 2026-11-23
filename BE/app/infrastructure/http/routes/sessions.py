"""UC02: Đăng ký, đăng nhập, làm mới và kết thúc phiên."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.application.use_cases import sessions as use_case
from app.domain.models.sessions import LoginRequest, RefreshRequest, RegisterRequest
from app.domain.ports.database import ProcedureSession
from app.infrastructure.http.dependencies import Identity, get_procedures

router = APIRouter()


@router.post("/auth/register", status_code=201)
async def register(
    body: RegisterRequest, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    return await use_case.register(
        body=body, session=session, password_hasher=identity.password_hasher
    )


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


@router.post("/auth/logout", status_code=204)
async def logout(
    body: RefreshRequest, identity: Identity, session: ProcedureSession = Depends(get_procedures)
):
    await use_case.logout(body=body, session=session, token_provider=identity.token_provider)
    return Response(status_code=204)
