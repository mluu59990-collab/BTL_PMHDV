"""UC03: Hồ sơ, mật khẩu và quyền của tài khoản hiện tại."""

from collections.abc import Mapping
from typing import Any

from application.domain.models.accounts.ho_so_ca_nhan import PasswordChange, ProfileUpdate
from application.domain.ngoai_le import ProcedureIntegrityError, UseCaseError
from application.domain.policies.quyen_tai_khoan import permissions_for
from application.domain.ports.bao_mat import PasswordHasher
from application.domain.ports.co_so_du_lieu import ProcedureSession


async def me(user: Mapping[str, Any]):
    return dict(user)


async def update_profile(body: ProfileUpdate, user: Mapping[str, Any], session: ProcedureSession):
    try:
        result = await session.call(
            "CALL sp_update_profile(:id,:full_name,:set_email,:email,:set_phone,:phone)",
            {
                "id": user["id"],
                "full_name": body.full_name,
                "set_email": "email" in body.model_fields_set,
                "email": body.email,
                "set_phone": "phone" in body.model_fields_set,
                "phone": body.phone,
            },
        )
        profile = result.mappings().first()
        if profile is None:
            raise UseCaseError(403, "Tài khoản không hoạt động")
        await session.commit()
    except ProcedureIntegrityError as exc:
        await session.rollback()
        if exc.details[0] == 1062:
            raise UseCaseError(409, "Email đã tồn tại") from None
        raise
    return dict(profile)


async def change_password(
    body: PasswordChange,
    user: Mapping[str, Any],
    session: ProcedureSession,
    password_hasher: PasswordHasher,
):
    if body.current_password == body.new_password:
        raise UseCaseError(422, "Mật khẩu mới phải khác mật khẩu hiện tại")
    result = await session.call("CALL sp_lock_password(:id)", {"id": user["id"]})
    password_hash = result.scalar_one_or_none()
    if password_hash is None:
        raise UseCaseError(403, "Tài khoản không hoạt động")
    if not await password_hasher.verify(body.current_password, password_hash):
        raise UseCaseError(401, "Mật khẩu hiện tại không đúng")
    new_hash = await password_hasher.hash(body.new_password)
    await session.call("CALL sp_change_password(:id,:hash)", {"id": user["id"], "hash": new_hash})
    await session.commit()
    return


async def permissions(user: Mapping[str, Any]):
    return {"role": user["role"], "permissions": permissions_for(user["role"])}
