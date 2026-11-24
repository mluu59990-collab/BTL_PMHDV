"""Use case dang ky."""

from application.domain.models.accounts.dang_ky import RegisterRequest
from application.domain.ngoai_le import ProcedureIntegrityError, UseCaseError
from application.domain.ports.bao_mat import PasswordHasher
from application.domain.ports.co_so_du_lieu import ProcedureSession


async def register(
    body: RegisterRequest, session: ProcedureSession, password_hasher: PasswordHasher
):
    hashed = await password_hasher.hash(body.password)
    try:
        result = await session.call(
            "CALL sp_register_user(:username,:email,:full_name,:phone,:password_hash,:role)",
            {
                "username": body.username,
                "email": str(body.email) if body.email else None,
                "full_name": body.full_name,
                "phone": body.phone,
                "password_hash": hashed,
                "role": body.role,
            },
        )
        user = dict(result.mappings().one())
        await session.commit()
    except ProcedureIntegrityError as exc:
        await session.rollback()
        if exc.details[0] == 1062:
            raise UseCaseError(409, "Tên đăng nhập hoặc email đã tồn tại") from None
        raise
    return user
