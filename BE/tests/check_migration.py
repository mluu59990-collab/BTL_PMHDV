"""Kiểm tra chuyển 40→29 bảng, không cộng trùng tiền và chặn tiền chưa phân bổ."""

import asyncio
import os
import sys
from pathlib import Path
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from support import statements

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "BE/scripts"))
from rut_gon_29_bang import migrate, tables


async def seed(c):
    for part in ("schema", "erp", "receivables"):
        for sql in statements(ROOT / "sql/legacy" / f"cms_logistics_{part}_40.sql"):
            await c.execute(text(sql))
    for sql in [
        "INSERT INTO nguoi_dung(ma,ten_dang_nhap,ho_ten,mat_khau_bam,vai_tro) VALUES (1,'testadmin','Test','unused','ADMIN')",
        "INSERT INTO khach_hang(ma,ten,so_dien_thoai,dia_chi,ma_nhan_vien_phu_trach) VALUES (1,'Test','0901234567','Test',1)",
        "INSERT INTO don_hang(ma,ma_don,ma_khach_hang,nguoi_tao,ten_nguoi_nhan,sdt_nguoi_nhan,dia_chi_nguoi_nhan,phi_van_chuyen) VALUES (1,'DH-TEST',1,1,'Test','0901234567','Test',80)",
        "INSERT INTO don_mua_hang(id,code,status,actor_id,customer_id,kind,shipment_id,quote_goods_vnd,quote_purchasing_fee_vnd,quote_shipping_fee_vnd) VALUES (1,'PO-TEST','SHOP_DISPATCHED',1,1,'ORDER',1,100,20,80)",
        "INSERT INTO lien_ket_van_chuyen(shipment_id,purchase_id) VALUES (1,1)",
        "INSERT INTO thanh_toan(ma,ma_don_hang,so_tien,loai_giao_dich,phuong_thuc,ma_tham_chieu,nguoi_tao) VALUES (1,1,80,'PAYMENT','CASH','OLD-RECEIPT',1)",
        "INSERT INTO giao_dich_tien(id,customer_id,transaction_type,amount,status,method,reference_code,idempotency_key,legacy_id,payload_hash,actor_id,reason,occurred_at) VALUES (1,1,'RECEIPT',80,'CONFIRMED','CASH','OLD-RECEIPT','old',1,REPEAT('a',64),1,'legacy',NOW()),(2,1,'RECEIPT',50,'CONFIRMED','CASH','MANUAL-RECEIPT','manual',NULL,REPEAT('b',64),1,'manual',NOW()),(3,1,'REFUND',10,'CONFIRMED','CASH','MANUAL-REFUND','refund',NULL,REPEAT('c',64),1,'refund',NOW())",
        "INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) VALUES (1,1,80,'legacy',1),(2,1,50,'manual',1),(3,1,10,'refund',1)",
    ]:
        await c.execute(text(sql))
    await c.commit()


async def main():
    if not os.getenv("CMS_TEST_DATABASE_URL"):
        raise RuntimeError("Chỉ chạy trên MySQL test riêng: đặt CMS_TEST_DATABASE_URL")
    url = make_url(os.environ["CMS_TEST_DATABASE_URL"])
    name = "cms_migration_test_" + uuid4().hex[:16]
    username = "migration_test_" + uuid4().hex[:12]
    password = uuid4().hex
    admin = create_async_engine(url)
    db = create_async_engine(url.set(database=name))
    limited = None
    try:
        async with admin.begin() as c:
            await c.exec_driver_sql(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        async with db.connect() as c:
            await c.exec_driver_sql("SET sql_notes=0")
            await seed(c)
            for part in ("procedures", "customers", "orders", "fulfillment", "reports"):
                for statement in statements(ROOT / "sql" / f"cms_logistics_{part}.sql"):
                    await c.execute(text(statement))
            await c.commit()
            await c.execute(text("DELETE FROM phan_bo_thanh_toan WHERE payment_id=2"))
            await c.commit()
            try:
                await migrate(c, apply=True)
            except ValueError as exc:
                assert "chưa phân bổ" in str(exc)
            else:
                raise AssertionError("Không chặn tiền chưa phân bổ")
            assert len(await tables(c)) == 40
            await c.execute(
                text(
                    "INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) VALUES (2,1,50,'manual',1)"
                )
            )
            await c.commit()
            await migrate(c, apply=True)
            assert (await c.execute(text("SELECT COUNT(*) FROM thanh_toan"))).scalar_one() == 3
            assert (
                await c.execute(text("SELECT status FROM don_mua_hang WHERE id=1"))
            ).scalar_one() == "PURCHASED"
            summary = (
                (await c.execute(text("CALL sp_purchase_payment_summary(1,1)"))).mappings().one()
            )
            assert summary["total_paid"] == 130 and summary["total_refunded"] == 10
            assert summary["amount_due"] == 80
            await migrate(c, apply=True)
            assert (await c.execute(text("SELECT COUNT(*) FROM thanh_toan"))).scalar_one() == 3
        async with admin.begin() as c:
            await c.execute(text(f"CREATE USER '{username}'@'%' IDENTIFIED BY '{password}'"))
            await c.execute(text(f"GRANT ALL ON `{name}`.* TO '{username}'@'%'"))
        limited = create_async_engine(url.set(database=name, username=username, password=password))
        async with limited.connect() as c:
            await migrate(c, apply=True)
            summary = (
                (await c.execute(text("CALL sp_purchase_payment_summary(1,1)"))).mappings().one()
            )
            assert summary["net_paid"] == 120
        print(
            "PASS: chặn tiền chưa phân bổ; chuyển thu/hoàn; không đếm trùng legacy; chạy lặp an toàn."
        )
    finally:
        if limited is not None:
            await limited.dispose()
        await db.dispose()
        async with admin.begin() as c:
            await c.exec_driver_sql(f"DROP DATABASE IF EXISTS `{name}`")
        async with admin.begin() as c:
            await c.execute(text(f"DROP USER IF EXISTS '{username}'@'%'"))
        await admin.dispose()


if __name__ == "__main__":
    asyncio.run(main())
