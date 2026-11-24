"""UC03: Hồ sơ, mật khẩu và quyền của tài khoản hiện tại."""

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from application.application.use_cases.accounts import ho_so_ca_nhan as use_case
from application.domain.models.accounts.ho_so_ca_nhan import PasswordChange, ProfileUpdate
from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import Identity, get_procedures
from application.infrastructure.http.xac_thuc import current_user

router = APIRouter()


@router.get("/auth/me")
async def me(user=Depends(current_user)):
    return await use_case.me(user=user)


@router.patch("/auth/me")
async def update_profile(
    body: ProfileUpdate,
    user=Depends(current_user),
    session: ProcedureSession = Depends(get_procedures),
):
    return await use_case.update_profile(body=body, user=user, session=session)


@router.post("/auth/change-password", status_code=204)
async def change_password(
    body: PasswordChange,
    identity: Identity,
    user=Depends(current_user),
    session: ProcedureSession = Depends(get_procedures),
):
    await use_case.change_password(
        body=body, user=user, session=session, password_hasher=identity.password_hasher
    )
    return Response(status_code=204)


@router.get("/auth/permissions")
async def permissions(user=Depends(current_user)):
    return await use_case.permissions(user=user)
