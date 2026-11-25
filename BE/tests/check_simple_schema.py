"""Kiểm tra 29→25: gom danh mục vào sản phẩm, giữ tiền/file/lịch sử và hai kho."""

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
from rut_gon_csdl import migrate


async def main():
    url = make_url(os.environ["CMS_TEST_DATABASE_URL"])
    name = "cms_25_test_" + uuid4().hex[:16]
    admin = create_async_engine(url)
    engine = create_async_engine(url.set(database=name))
    try:
        async with admin.begin() as c:
            await c.exec_driver_sql(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        async with engine.connect() as c:
            await c.exec_driver_sql("SET sql_notes=0")
            for file in (
                ROOT / "sql/cms_logistics_schema.sql",
                ROOT / "sql/legacy/cms_logistics_erp_29.sql",
            ):
                for sql in statements(file):
                    await c.execute(text(sql))
            for sql in [
                "INSERT INTO nguoi_dung(ma,ten_dang_nhap,ho_ten,mat_khau_bam,vai_tro) VALUES (1,'admin','Test','unused','ADMIN')",
                "INSERT INTO khach_hang(ma,ten,so_dien_thoai,dia_chi,ma_nhan_vien_phu_trach) VALUES (1,'Test','0901234567','Hà Nội',1)",
                "INSERT INTO quoc_gia(id,code,status,actor_id,name) VALUES (1,'CN','ACTIVE',1,'Trung Quốc')",
                "INSERT INTO don_vi_tinh(id,code,status,actor_id,name) VALUES (2,'CAI','ACTIVE',1,'Cái')",
                "INSERT INTO nhom_san_pham(id,code,status,actor_id,name) VALUES (3,'MAY_MAC','ACTIVE',1,'May mặc')",
                "INSERT INTO quy_cach_dong_goi(id,code,status,actor_id,name) VALUES (4,'THUNG','ACTIVE',1,'Thùng')",
                "INSERT INTO san_pham(id,code,status,actor_id,customer_id,name_vi,name_en,hs_code,declared_price_usd,country_code,unit_code,category_code,package_type_code,active) VALUES (5,'AO-TEST','DECLARED',1,1,'Áo thun','T-shirt','61091000',2,'CN','CAI','MAY_MAC','THUNG',TRUE)",
                "INSERT INTO don_mua_hang(id,code,status,actor_id,customer_id,kind,quote_goods_vnd) VALUES (6,'PO-TEST','SUBMITTED',1,1,'ORDER',100)",
                "INSERT INTO thanh_toan(ma_don_mua,so_tien,loai_giao_dich,phuong_thuc,ma_tham_chieu,nguoi_tao) VALUES (6,80,'PAYMENT','CASH','THU-TEST',1)",
                "INSERT INTO tep_dinh_kem(entity,record_id,actor_id,file_name,media_type,content) VALUES ('products',5,1,'test.txt','text/plain',X'54455354')",
            ]:
                await c.execute(text(sql))
            await c.commit()
            await migrate(c, apply=False)
            assert (
                len(
                    (
                        await c.exec_driver_sql("SHOW FULL TABLES WHERE Table_type='BASE TABLE'")
                    ).all()
                )
                == 29
            )
            await migrate(c, apply=True)
            product = (
                (await c.execute(text("CALL sp_record_get('products',5,FALSE)"))).mappings().one()
            )
            import json

            data = (
                json.loads(product["data"]) if isinstance(product["data"], str) else product["data"]
            )
            assert (
                data["unit"] == "Cái"
                and data["category"] == "May mặc"
                and data["packaging"] == "Thùng"
            )
            assert data["hs_code"] == "61091000" and data["country_code"] == "CN"
            summary = (
                (await c.execute(text("CALL sp_purchase_payment_summary(1,6)"))).mappings().one()
            )
            assert summary["net_paid"] == 80 and summary["amount_due"] == 20
            assert (
                await c.execute(text("SELECT content FROM tep_dinh_kem"))
            ).scalar_one() == b"TEST"
            await migrate(c, apply=True)
            assert (await c.execute(text("SELECT COUNT(*) FROM kho_hang"))).scalar_one() == 2
        print(
            "PASS: migration 29→25 giữ tiền/file/HS, chuyển tên danh mục vào sản phẩm, chạy lặp an toàn."
        )
    finally:
        await engine.dispose()
        async with admin.begin() as c:
            await c.exec_driver_sql(f"DROP DATABASE IF EXISTS `{name}`")
        await admin.dispose()


if __name__ == "__main__":
    asyncio.run(main())
