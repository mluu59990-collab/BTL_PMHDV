"""Gom sản phẩm vào một bảng, giữ hai kho CN/VN: schema 29 → 25 bảng.

Mặc định chỉ kiểm tra. Dừng BE/Gateway trước khi chạy --apply.
Backup riêng được tạo trước DDL; tài khoản DB cần quyền DDL trong database này.
"""

import argparse
import asyncio
import os
import tempfile
from pathlib import Path

from dotenv import dotenv_values
from ho_tro_chuyen_db import save_backup, snapshot
from rut_gon_29_bang import install_procedures, query, tables
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[2]
CATALOGS = ("quoc_gia", "don_vi_tinh", "nhom_san_pham", "quy_cach_dong_goi")
RENAMES = {"unit_code": "unit", "category_code": "category", "package_type_code": "packaging"}


async def migrate(conn, *, apply=False, backup_dir=None):
    names = await tables(conn)
    if len(names) == 25 and not names.intersection(CATALOGS):
        if apply:
            await install_procedures(conn, legacy25=True)
        print("DB đã có 25 bảng; không chuyển dữ liệu sản phẩm lần nữa.")
        return
    if len(names) != 29 or not set(CATALOGS) <= names:
        raise ValueError("Cần schema 29 bảng trước khi chạy; không tự sửa phiên bản khác")
    warehouses = [dict(r) for r in (await query(conn, "SELECT * FROM kho_hang")).mappings()]
    if any(r["ma_quoc_gia"] not in ("CN", "VN") for r in warehouses) or any(
        sum(r["ma_quoc_gia"] == code for r in warehouses) > 1 for code in ("CN", "VN")
    ):
        raise ValueError("Cần gộp các kho trùng quốc gia trước, giữ lịch sử kiện; chưa thay đổi DB")
    old = await snapshot(conn)
    old_products = old["tables"]["san_pham"]["rows"]
    lookup = {
        table: {r["code"]: r["name"] for r in old["tables"][table]["rows"]} for table in CATALOGS
    }
    expected_products = []
    for row in old_products:
        row = dict(row)
        for field, table in (
            ("unit_code", "don_vi_tinh"),
            ("category_code", "nhom_san_pham"),
            ("package_type_code", "quy_cach_dong_goi"),
        ):
            value = row.pop(field)
            row[RENAMES[field]] = lookup[table].get(value, value)
        expected_products.append(row)
    if not apply:
        print(
            f"Đủ điều kiện 29 → 25 bảng: {len(old_products)} sản phẩm; đơn vị/nhóm/đóng gói lưu trực tiếp, hai kho CN/VN."
        )
        return
    folder = backup_dir or Path(tempfile.gettempdir()) / "cms_logistics_before25"
    backup = save_backup(old, folder)
    print(f"Backup trước chuyển DB: {backup}", flush=True)
    await conn.commit()
    await query(conn, "DROP VIEW IF EXISTS v_du_lieu_nghiep_vu")
    fks = (
        await query(
            conn,
            """SELECT TABLE_NAME,CONSTRAINT_NAME FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME IN ('san_pham','chi_tiet_to_khai')
        AND REFERENCED_TABLE_NAME IN ('quoc_gia','don_vi_tinh','nhom_san_pham','quy_cach_dong_goi')""",
        )
    ).all()
    for table, name in fks:
        await query(conn, f"ALTER TABLE `{table}` DROP FOREIGN KEY `{name}`")
    await query(
        conn,
        """ALTER TABLE san_pham
        CHANGE unit_code unit VARCHAR(250) NOT NULL,
        CHANGE category_code category VARCHAR(250) NULL,
        CHANGE package_type_code packaging VARCHAR(250) NULL""",
    )
    await query(conn, "ALTER TABLE chi_tiet_to_khai CHANGE unit_code unit VARCHAR(250) NOT NULL")
    await query(
        conn,
        "ALTER TABLE san_pham ADD CONSTRAINT ck_san_pham_xuat_xu CHECK (country_code REGEXP '^[A-Z]{2}$')",
    )
    for row in expected_products:
        await query(
            conn,
            "UPDATE san_pham SET unit=:unit,category=:category,packaging=:packaging WHERE id=:id",
            **row,
        )
    for code, name in lookup["don_vi_tinh"].items():
        await query(
            conn, "UPDATE chi_tiet_to_khai SET unit=:name WHERE unit=:code", name=name, code=code
        )
    await conn.commit()
    for table in CATALOGS:
        await query(conn, f"DROP TABLE `{table}`")
    indexes = (await query(conn, "SHOW INDEX FROM kho_hang WHERE Key_name='uq_kho_quoc_gia'")).all()
    if not indexes:
        await query(conn, "ALTER TABLE kho_hang ADD UNIQUE KEY uq_kho_quoc_gia(ma_quoc_gia)")
    for code, name in (("CN", "Kho Trung Quốc"), ("VN", "Kho Việt Nam")):
        await query(
            conn,
            """INSERT INTO kho_hang(ma_kho,ten,dia_chi,ma_quoc_gia,dang_hoat_dong)
            SELECT :warehouse,:name,:name,:code,TRUE
            WHERE NOT EXISTS(SELECT 1 FROM kho_hang WHERE ma_quoc_gia=:code)""",
            warehouse=code + "01",
            name=name,
            code=code,
        )
        await query(
            conn, "UPDATE kho_hang SET dang_hoat_dong=TRUE WHERE ma_quoc_gia=:code", code=code
        )
    await install_procedures(conn, legacy25=True)
    now = await snapshot(conn)
    assert len(now["tables"]) == 25
    assert sorted(now["tables"]["san_pham"]["rows"], key=repr) == sorted(
        expected_products, key=repr
    )
    for table, content in old["tables"].items():
        if table in CATALOGS or table in ("san_pham", "chi_tiet_to_khai", "kho_hang"):
            continue
        assert sorted(content["rows"], key=repr) == sorted(
            now["tables"][table]["rows"], key=repr
        ), table
    expected_lines = []
    for row in old["tables"]["chi_tiet_to_khai"]["rows"]:
        row = dict(row)
        code = row.pop("unit_code")
        row["unit"] = lookup["don_vi_tinh"].get(code, code)
        expected_lines.append(row)
    assert sorted(now["tables"]["chi_tiet_to_khai"]["rows"], key=repr) == sorted(
        expected_lines, key=repr
    )
    print("PASS: 25 bảng, hai kho CN/VN; giữ dữ liệu sản phẩm, đơn, tiền, hóa đơn và chứng từ.")


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--backup-dir", type=Path)
    args = parser.parse_args()
    config = dotenv_values(ROOT / "BE/.env")
    engine = create_async_engine(os.getenv("DATABASE_URL") or config["DATABASE_URL"])
    try:
        async with engine.connect() as conn:
            await migrate(conn, apply=args.apply, backup_dir=args.backup_dir)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
