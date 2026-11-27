"""Chuyển DB 25 → 23 bảng: bỏ file đính kèm, bỏ bộ đếm, ID tự tăng từng bảng.

Dừng BE/Gateway trước khi chạy --apply. Mặc định chỉ kiểm tra.
Dữ liệu/file cũ được sao lưu riêng trước DDL; các ID và mã chứng từ cũ giữ nguyên.
"""

import argparse
import asyncio
import os
import tempfile
from pathlib import Path

from dotenv import dotenv_values
from ho_tro_chuyen_db import save_backup, snapshot
from rut_gon_29_bang import install_procedures, query, tables
from rut_gon_san_pham import REMOVED_PRODUCT_FIELDS
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[2]
MASTERS = (
    "san_pham",
    "don_mua_hang",
    "theo_doi_mua_hang",
    "doi_tac",
    "thong_tin_xuat_hoa_don",
    "hop_dong",
    "to_khai_hai_quan",
    "hoa_don",
)
COLUMNS = {
    "hop_dong": ("signed_attachment_id", "published_attachment_id", "customer_attachment_id"),
    "hoa_don": ("official_attachment_id", "published_attachment_id"),
}
REMOVED = ("tep_dinh_kem", "bo_dem_chung_tu")
OBSOLETE = (
    "sp_record_attach",
    "sp_record_files",
    "sp_record_file",
    "sp_record_next_number",
    "sp_record_advance_sequence",
)


async def migrate(conn, *, apply=False, backup_dir=None):
    names = await tables(conn)
    if len(names) == 23 and not names.intersection(REMOVED):
        if apply:
            await install_procedures(conn)
        print("DB đã có 23 bảng; không đổi ID hay dữ liệu cũ.")
        return
    if len(names) != 25 or not set(REMOVED) <= names:
        raise ValueError("Cần DB phiên bản 25 bảng đầy đủ trước khi chuyển")
    old = await snapshot(conn)
    if not apply:
        print(
            f"Đủ điều kiện: 25 → 23 bảng; {len(old['tables']['tep_dinh_kem']['rows'])} file sẽ được giữ trong backup, bỏ khỏi DB."
        )
        return
    backup = save_backup(old, backup_dir or Path(tempfile.gettempdir()) / "cms_logistics_before23")
    print(f"Backup trước chuyển: {backup}", flush=True)
    await conn.commit()
    await query(conn, "DROP VIEW IF EXISTS v_du_lieu_nghiep_vu")
    fks = (
        await query(
            conn,
            """SELECT TABLE_NAME,CONSTRAINT_NAME FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA=DATABASE() AND REFERENCED_TABLE_NAME='tep_dinh_kem'""",
        )
    ).all()
    for table, name in fks:
        if table not in COLUMNS:
            raise ValueError(f"Có liên kết file ngoài schema dự kiến: {table}")
        await query(conn, f"ALTER TABLE `{table}` DROP FOREIGN KEY `{name}`")
    for table, columns in COLUMNS.items():
        for column in columns:
            await query(conn, f"ALTER TABLE `{table}` DROP COLUMN `{column}`")
    # MySQL yêu cầu tháo FK tham chiếu trước khi thêm AUTO_INCREMENT cho khóa chính.
    references = (
        await query(
            conn,
            """SELECT k.TABLE_NAME,k.CONSTRAINT_NAME,k.COLUMN_NAME,
        k.REFERENCED_TABLE_NAME,k.REFERENCED_COLUMN_NAME,r.UPDATE_RULE,r.DELETE_RULE
        FROM information_schema.KEY_COLUMN_USAGE k JOIN information_schema.REFERENTIAL_CONSTRAINTS r
        ON r.CONSTRAINT_SCHEMA=k.CONSTRAINT_SCHEMA AND r.TABLE_NAME=k.TABLE_NAME
        AND r.CONSTRAINT_NAME=k.CONSTRAINT_NAME
        WHERE k.TABLE_SCHEMA=DATABASE() AND k.REFERENCED_TABLE_NAME IS NOT NULL
        ORDER BY k.TABLE_NAME,k.CONSTRAINT_NAME,k.ORDINAL_POSITION""",
        )
    ).all()
    groups = {}
    for table, name, column, parent, target, update, delete in references:
        if parent in MASTERS:
            group = groups.setdefault((table, name, parent, update, delete), [])
            group.append((column, target))
    for table, name, _parent, _update, _delete in groups:
        await query(conn, f"ALTER TABLE `{table}` DROP FOREIGN KEY `{name}`")
    for table in MASTERS:
        await query(conn, f"ALTER TABLE `{table}` MODIFY id BIGINT NOT NULL AUTO_INCREMENT")
    for (table, name, parent, update, delete), columns in groups.items():
        source = ",".join(f"`{column}`" for column, target in columns)
        target = ",".join(f"`{target}`" for column, target in columns)
        await query(
            conn,
            f"ALTER TABLE `{table}` ADD CONSTRAINT `{name}` FOREIGN KEY ({source}) REFERENCES `{parent}` ({target}) ON UPDATE {update} ON DELETE {delete}",
        )
    for table in REMOVED:
        await query(conn, f"DROP TABLE `{table}`")
    owner = (await query(conn, "SELECT CURRENT_USER()")).scalar_one()
    for name in OBSOLETE:
        definer = (
            await query(
                conn,
                "SELECT DEFINER FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE() AND ROUTINE_NAME=:name",
                name=name,
            )
        ).scalar_one_or_none()
        if definer == owner:
            await query(conn, f"DROP PROCEDURE `{name}`")
    await install_procedures(conn)
    now = await snapshot(conn)
    assert len(now["tables"]) == 23
    for table, content in old["tables"].items():
        if table in REMOVED:
            continue
        expected = [
            {k: v for k, v in row.items() if k not in COLUMNS.get(table, ())}
            for row in content["rows"]
        ]
        if table == "san_pham":
            for row in expected:
                for field in REMOVED_PRODUCT_FIELDS:
                    row.pop(field, None)
        if table == "don_mua_hang":
            for row in expected:
                row.setdefault("quote_freight", None)
        assert sorted(expected, key=repr) == sorted(now["tables"][table]["rows"], key=repr), table
    for table in MASTERS:
        extra = (
            await query(
                conn,
                "SELECT EXTRA FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=:table AND COLUMN_NAME='id'",
                table=table,
            )
        ).scalar_one()
        assert "auto_increment" in extra, table
    print("PASS: 23 bảng, giữ nguyên ID, mã chứng từ, thu/hoàn, nội dung hóa đơn và lịch sử.")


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
