"""Rút schema 40 bảng về 29 bảng; mặc định chỉ kiểm tra, --apply mới thay đổi.

Dừng BE/Gateway khi chạy. DDL MySQL tự commit; backup riêng được tạo trước DDL.
Dùng DATABASE_URL hoặc BE/.env; không cần quyền quản trị MySQL toàn máy.
"""

import argparse
import asyncio
import os
import re
import tempfile
from decimal import Decimal
from pathlib import Path

from dotenv import dotenv_values
from ho_tro_chuyen_db import save_backup, snapshot, statements
from rut_gon_san_pham import drop_unused_product_columns
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[2]
REMOVED = (
    "phan_bo_hoa_don",
    "phan_bo_thanh_toan",
    "duyet_cong_no",
    "khoan_phai_thu",
    "lien_ket_van_chuyen",
    "chinh_sach_cong_no",
    "ngoai_le_doi_soat",
    "giao_dich_tien",
    "uy_quyen_thuong_hieu",
    "bang_phi_lcc",
    "quyen_duyet_chung_tu",
)
STATES = {
    "don_mua_hang": {
        "CHECK_RATE": "DRAFT",
        "WAIT_ACCOUNTANT": "SUBMITTED",
        "SHOP_DISPATCHED": "PURCHASED",
        "CN_WAREHOUSE": "PURCHASED",
        "VN_WAREHOUSE": "PURCHASED",
        "RECEIVED": "PURCHASED",
    },
    "hop_dong": {
        "PENDING_SALES_APPROVAL": "DRAFT",
        "SALES_APPROVED": "DRAFT",
        "DIRECTOR_SIGNED": "SIGNED",
        "ACCOUNTING_RECEIVED": "ARCHIVED",
    },
    "hoa_don": {
        "WAITING": "DRAFT",
        "SALES_REVIEW": "DRAFT",
        "SALES_APPROVED": "DRAFT",
        "DIRECTOR_APPROVED": "DRAFT",
        "RETURNED_TO_ACCOUNTING": "COMPLETED",
    },
}
ALLOWED = {
    "don_mua_hang": ("DRAFT", "QUOTED", "SUBMITTED", "PURCHASED", "COMPLETED", "CANCELLED"),
    "hop_dong": (
        "DRAFT",
        "SIGNED",
        "SENT_TO_CUSTOMER",
        "CUSTOMER_RETURNED",
        "ARCHIVED",
        "CANCELLED",
    ),
    "hoa_don": ("DRAFT", "OFFICIAL", "SENT_TO_CUSTOMER", "COMPLETED", "CANCELLED"),
}


async def query(conn, sql, **params):
    return await conn.execute(text(sql), params)


async def tables(conn):
    return set((await query(conn, "SHOW FULL TABLES WHERE Table_type='BASE TABLE'")).scalars())


async def preflight(conn):
    # Không tự gán tiền chưa phân bổ, không gộp nhiều chuyến làm mất lịch sử.
    bad = (
        await query(
            conn,
            """SELECT g.id FROM giao_dich_tien g
        LEFT JOIN phan_bo_thanh_toan a ON a.payment_id=g.id
        WHERE g.status='CONFIRMED' AND g.legacy_id IS NULL
        GROUP BY g.id,g.amount HAVING COALESCE(SUM(a.amount),0)<>g.amount""",
        )
    ).all()
    if bad:
        raise ValueError("Có tiền đã xác nhận chưa phân bổ đủ; cần xử lý trước khi chuyển DB")
    bad = (
        await query(
            conn,
            """SELECT p.id FROM don_mua_hang p
        JOIN lien_ket_van_chuyen l ON l.purchase_id=p.id
        GROUP BY p.id,p.shipment_id HAVING COUNT(*)>1 OR MAX(l.shipment_id)<>p.shipment_id
        OR p.shipment_id IS NULL""",
        )
    ).all()
    if bad:
        raise ValueError("Có đơn mua có nhiều chuyến hoặc liên kết không khớp; chưa thể rút gọn")
    # Các khoản cộng/trừ thủ công không có cột tương ứng trong báo giá đơn giản.
    if (
        await query(
            conn,
            """SELECT COUNT(*) FROM khoan_phai_thu
        WHERE status='POSTED' AND charge_type IN ('SURCHARGE','DISCOUNT','ADJUSTMENT')""",
        )
    ).scalar_one():
        raise ValueError("Có phụ thu/điều chỉnh thủ công; cần đưa vào báo giá trước khi rút gọn")
    mirrors = (
        await query(
            conn,
            """SELECT g.id FROM giao_dich_tien g
        JOIN thanh_toan t ON t.ma=g.legacy_id
        WHERE g.status<>'CONFIRMED' OR g.amount<>t.so_tien
        OR (g.transaction_type='REFUND')<>(t.loai_giao_dich='REFUND')""",
        )
    ).all()
    if mirrors:
        raise ValueError("Giao dịch đồng bộ cũ lệch sổ thu/hoàn; dừng để tránh cộng trùng tiền")
    return [
        dict(r)
        for r in (
            await query(
                conn,
                """SELECT a.id,a.order_id,a.amount,
        g.transaction_type,g.method,g.actor_id,g.occurred_at
        FROM phan_bo_thanh_toan a JOIN giao_dich_tien g ON g.id=a.payment_id
        WHERE g.status='CONFIRMED' AND g.legacy_id IS NULL ORDER BY a.id""",
            )
        ).mappings()
    ]


async def install_procedures(conn, *, legacy29=False, legacy25=False):
    """Giữ thủ tục nền do root sở hữu; thay thủ tục nghiệp vụ do user hiện tại tạo."""
    owner = (await query(conn, "SELECT CURRENT_USER()")).scalar_one()
    existing = dict(
        (
            await query(
                conn,
                "SELECT ROUTINE_NAME,DEFINER FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE() AND ROUTINE_TYPE='PROCEDURE'",
            )
        ).all()
    )
    for name, definer in existing.items():
        if definer == owner and (
            name.startswith("sp_fin_")
            or name
            in {"sp_record_can_approve", "sp_record_effective_lcc", "sp_record_set_approver"}
        ):
            await query(conn, f"DROP PROCEDURE `{name}`")
    if not legacy25 and not legacy29:
        columns = await query(conn, "SHOW COLUMNS FROM don_mua_hang LIKE 'quote_freight'")
        if columns.first() is None:
            await query(conn, "ALTER TABLE don_mua_hang ADD COLUMN quote_freight JSON")
    for file in (
        "procedures",
        "customers",
        "orders",
        "fulfillment",
        "payments",
        "reports",
        "erp",
        "ho_so_procedures",
    ):
        path = ROOT / "sql" / f"cms_logistics_{file}.sql"
        if legacy29 and file in ("erp", "ho_so_procedures"):
            path = ROOT / "sql/legacy" / f"cms_logistics_{file}_29.sql"
        if legacy25 and file in ("erp", "ho_so_procedures"):
            path = ROOT / "sql/legacy" / f"cms_logistics_{file}_25.sql"
        for statement in statements(path):
            match = re.search(
                r"(?:CREATE PROCEDURE|DROP PROCEDURE IF EXISTS)\s+(\w+)", statement, re.I
            )
            if match and match[1] in existing and existing[match[1]] != owner:
                # Thủ tục auth/kho/đơn không thay đổi cấu trúc; không cần quyền SYSTEM_USER.
                continue
            await conn.execute(text(statement))
    if not legacy29 and not legacy25:
        await drop_unused_product_columns(conn)
    await conn.commit()


async def migrate(conn, *, apply=False, backup_dir=None):
    names = await tables(conn)
    if len(names) == 29 and not names.intersection(REMOVED):
        if apply:
            await install_procedures(conn, legacy29=True)
        print(
            "Schema đã có 29 bảng; "
            + ("đã đồng bộ thủ tục, " if apply else "")
            + "không chuyển tiền lần nữa."
        )
        return
    if len(names) != 40 or not set(REMOVED) <= names:
        raise ValueError("Chỉ hỗ trợ schema 40 bảng đầy đủ; không tự sửa DB không rõ phiên bản")
    additions = await preflight(conn)
    old = await snapshot(conn)
    old_net = sum(
        (
            r["so_tien"] * (1 if r["loai_giao_dich"] == "PAYMENT" else -1)
            for r in old["tables"]["thanh_toan"]["rows"]
        ),
        Decimal(0),
    )
    expected_net = old_net + sum(
        (r["amount"] * (1 if r["transaction_type"] == "RECEIPT" else -1) for r in additions),
        Decimal(0),
    )
    if not apply:
        print(
            f"Đủ điều kiện: 40 → 29 bảng; chuyển {len(additions)} phân bổ thu/hoàn, không cộng trùng bản đồng bộ."
        )
        return
    folder = backup_dir or Path(tempfile.gettempdir()) / "cms_logistics_before29"
    backup = save_backup(old, folder)
    print(f"Backup dữ liệu, cấu trúc và thủ tục: {backup}", flush=True)
    await conn.commit()
    # Thu/hoàn chuyển theo đích, giữ nguyên ID và mã tham chiếu của sổ cũ.
    await query(
        conn,
        "ALTER TABLE thanh_toan MODIFY ma_don_hang BIGINT NULL, ADD ma_don_mua BIGINT NULL, ADD CONSTRAINT fk_tt_don_mua FOREIGN KEY (ma_don_mua) REFERENCES don_mua_hang(id)",
    )
    await query(
        conn,
        """UPDATE thanh_toan t JOIN don_mua_hang p ON p.shipment_id=t.ma_don_hang
        SET t.ma_don_mua=p.id,t.ma_don_hang=NULL""",
    )
    for r in additions:
        await query(
            conn,
            """INSERT INTO thanh_toan
            (ma_don_mua,so_tien,loai_giao_dich,phuong_thuc,ma_tham_chieu,nguoi_tao,ngay_tao)
            VALUES (:order_id,:amount,:kind,:method,:reference,:actor_id,:occurred_at)""",
            **r,
            kind="PAYMENT" if r["transaction_type"] == "RECEIPT" else "REFUND",
            reference=f"MIG29-ALLOC-{r['id']}",
        )
    await conn.commit()
    await query(
        conn,
        "ALTER TABLE thanh_toan ADD CONSTRAINT ck_tt_mot_dich CHECK ((ma_don_hang IS NULL)<>(ma_don_mua IS NULL))",
    )
    for table, mapping in STATES.items():
        checks = (
            await query(
                conn,
                """SELECT tc.CONSTRAINT_NAME,cc.CHECK_CLAUSE
            FROM information_schema.TABLE_CONSTRAINTS tc JOIN information_schema.CHECK_CONSTRAINTS cc
            ON tc.CONSTRAINT_SCHEMA=cc.CONSTRAINT_SCHEMA AND tc.CONSTRAINT_NAME=cc.CONSTRAINT_NAME
            WHERE tc.TABLE_SCHEMA=DATABASE() AND tc.TABLE_NAME=:table AND tc.CONSTRAINT_TYPE='CHECK'""",
                table=table,
            )
        ).all()
        for name, clause in checks:
            if "`status`" in clause:
                await query(conn, f"ALTER TABLE `{table}` DROP CHECK `{name}`")
        if table == "don_mua_hang":
            await query(
                conn,
                "UPDATE don_mua_hang SET status=COALESCE(resume_status,'PURCHASED') WHERE status='ON_HOLD'",
            )
        for before, after in mapping.items():
            await query(
                conn,
                f"UPDATE `{table}` SET status=:after WHERE status=:before",
                before=before,
                after=after,
            )
        values = ",".join("'" + s + "'" for s in ALLOWED[table])
        await query(
            conn,
            f"ALTER TABLE `{table}` ADD CONSTRAINT ck_{table}_status29 CHECK (status IN ({values}))",
        )
    fk = (
        (
            await query(
                conn,
                """SELECT CONSTRAINT_NAME FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='san_pham' AND COLUMN_NAME='brand_right_id'
        AND REFERENCED_TABLE_NAME IS NOT NULL""",
            )
        )
        .scalars()
        .all()
    )
    for name in fk:
        await query(conn, f"ALTER TABLE san_pham DROP FOREIGN KEY `{name}`")
    await query(conn, "DROP VIEW IF EXISTS v_du_lieu_nghiep_vu")
    await query(conn, "ALTER TABLE san_pham DROP COLUMN brand_right_id")
    await query(conn, "ALTER TABLE don_mua_hang DROP COLUMN resume_status")
    for table in REMOVED:
        await query(conn, f"DROP TABLE `{table}`")
    await install_procedures(conn, legacy29=True)
    await conn.commit()
    assert len(await tables(conn)) == 29
    actual_net = (
        await query(
            conn,
            "SELECT COALESCE(SUM(IF(loai_giao_dich='PAYMENT',so_tien,-so_tien)),0) FROM thanh_toan",
        )
    ).scalar_one()
    assert actual_net == expected_net, "Tổng tiền sau chuyển không khớp"
    # Dữ liệu các bảng giữ lại chỉ được thay đổi cột/trạng thái đã khai báo ở trên.
    now = await snapshot(conn)
    for table, content in old["tables"].items():
        if table in REMOVED or table == "thanh_toan":
            continue
        expected = content["rows"]
        actual = now["tables"][table]["rows"]
        for row in expected:
            if table == "san_pham":
                row.pop("brand_right_id", None)
            if table in STATES:
                if row["status"] == "ON_HOLD":
                    row["status"] = row.get("resume_status") or "PURCHASED"
                row["status"] = STATES[table].get(row["status"], row["status"])
            if table == "don_mua_hang":
                row.pop("resume_status", None)
        assert sorted(expected, key=repr) == sorted(actual, key=repr), (
            f"Dữ liệu thay đổi ngoài dự kiến: {table}"
        )
    print(f"PASS: 29 bảng, giữ dữ liệu nghiệp vụ và thu/hoàn thực nhận {actual_net} VND.")


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--backup-dir", type=Path)
    args = parser.parse_args()
    config = dotenv_values(ROOT / "BE/.env")
    url = os.getenv("DATABASE_URL") or config["DATABASE_URL"]
    engine = create_async_engine(url)
    try:
        async with engine.connect() as conn:
            await migrate(conn, apply=args.apply, backup_dir=args.backup_dir)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
