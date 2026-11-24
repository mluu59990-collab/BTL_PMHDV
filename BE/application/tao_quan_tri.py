"""Tạo ADMIN đầu tiên qua CLI, sử dụng cấu hình database của Backend."""

import argparse
import asyncio
from getpass import getpass

from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine

from application.domain.models.common.kiem_tra import Name
from application.infrastructure.security.mat_khau import Argon2PasswordHasher


class AdminInput(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_.-]{3,50}$")
    full_name: Name
    password: str = Field(min_length=8, max_length=128, repr=False)


async def create_initial_admin(engine: AsyncEngine, admin: AdminInput) -> int:
    password_hash = await Argon2PasswordHasher().hash(admin.password)
    async with engine.connect() as conn:
        # MySQL advisory locks also serialize calls when nguoi_dung is empty.
        lock_name = await conn.scalar(
            text("SELECT SHA2(CONCAT(DATABASE(), '-initial-admin'), 256)")
        )
        locked = await conn.scalar(text("SELECT GET_LOCK(:name, 10)"), {"name": lock_name})
        if locked != 1:
            raise RuntimeError("Không lấy được khóa khởi tạo ADMIN. Hãy thử lại.")
        try:
            result = await conn.execute(
                text("CALL sp_bootstrap_admin(:username,:full_name,:password_hash)"),
                {
                    "username": admin.username,
                    "full_name": admin.full_name,
                    "password_hash": password_hash,
                },
            )
            user_id = result.scalar_one()
            await conn.commit()
            return user_id
        finally:
            await conn.rollback()
            await conn.execute(text("DO RELEASE_LOCK(:name)"), {"name": lock_name})


async def run(admin: AdminInput) -> int:
    from application.infrastructure.db.phien_ket_noi import engine

    try:
        return await create_initial_admin(engine, admin)
    finally:
        await engine.dispose()


def main():
    parser = argparse.ArgumentParser(description="Tạo ADMIN đầu tiên cho database đã cấu hình.")
    parser.add_argument("--username", required=True)
    parser.add_argument("--full-name", required=True)
    args = parser.parse_args()
    import sys

    if not sys.stdin.isatty():
        parser.error("Hãy chạy trong terminal tương tác để nhập mật khẩu.")
    password = getpass("Mật khẩu ADMIN: ")
    if getpass("Nhập lại mật khẩu: ") != password:
        parser.error("Hai mật khẩu không khớp.")
    try:
        admin = AdminInput(username=args.username, full_name=args.full_name, password=password)
    except ValidationError as exc:
        parser.error(str(exc.errors(include_input=False, include_url=False)))
    try:
        user_id = asyncio.run(run(admin))
    except IntegrityError:
        parser.exit(1, "Tên đăng nhập đã tồn tại. Chọn tên khác.\n")
    except DBAPIError as exc:
        if exc.orig.args[:2] == (1644, "ADMIN_EXISTS"):
            parser.exit(1, "Database đã có tài khoản ADMIN.\n")
        parser.exit(1, "Không tạo được ADMIN. Kiểm tra kết nối và SQL khởi tạo.\n")
    except RuntimeError as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Đã tạo ADMIN {admin.username} (ID {user_id}).")


if __name__ == "__main__":
    main()
