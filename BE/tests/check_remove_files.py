"""Kiểm thử 25→23 bảng, giữ ID/tiền/chứng từ và cấp ID độc lập sau chuyển."""

import asyncio
import json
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
from bo_file_va_bo_dem import migrate


async def main():
    url = make_url(os.environ["CMS_TEST_DATABASE_URL"])
    name = "cms_23_test_" + uuid4().hex[:16]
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
                ROOT / "sql/legacy/cms_logistics_erp_25.sql",
            ):
                for sql in statements(file):
                    await c.execute(text(sql))
            for sql in [
                "INSERT INTO nguoi_dung(ma,ten_dang_nhap,ho_ten,mat_khau_bam,vai_tro) VALUES (1,'admin','Test','unused','ADMIN')",
                "INSERT INTO khach_hang(ma,ten,so_dien_thoai,dia_chi,ma_nhan_vien_phu_trach) VALUES (1,'Test','0901234567','Hà Nội',1)",
                "INSERT INTO san_pham(id,code,status,actor_id,customer_id,name_vi,hs_code,country_code,unit,active) VALUES (41,'SP-OLD','DRAFT',1,1,'Áo','61091000','CN','Cái',TRUE)",
                "INSERT INTO don_mua_hang(id,code,status,actor_id,customer_id,kind,quote_goods_vnd) VALUES (42,'PO-OLD','SUBMITTED',1,1,'ORDER',100)",
                "INSERT INTO thanh_toan(ma_don_mua,so_tien,loai_giao_dich,phuong_thuc,ma_tham_chieu,nguoi_tao) VALUES (42,80,'PAYMENT','CASH','THU-OLD',1)",
                "INSERT INTO thong_tin_xuat_hoa_don(id,code,status,actor_id,customer_id,name,party_type,tax_code,address) VALUES (43,'KHHD','ACTIVE',1,1,'Test','COMPANY','0101234567','Hà Nội')",
                "INSERT INTO tep_dinh_kem(id,entity,record_id,actor_id,file_name,media_type,content) VALUES (1,'contracts',44,1,'contract.pdf','application/pdf',X'54455354'),(2,'invoices',45,1,'invoice.pdf','application/pdf',X'54455354')",
                "INSERT INTO hop_dong(id,code,status,actor_id,customer_id,invoice_customer_id,title,issued_on,terms,issuer_name,signed_attachment_id) VALUES (44,'HD-2026-000001','SIGNED',1,1,43,'Hợp đồng','2026-11-25','Demo','Test',1)",
                "INSERT INTO hoa_don(id,code,status,actor_id,customer_id,contract_id,official_number,issued_on,official_attachment_id) VALUES (45,'INV-OLD','OFFICIAL',1,1,44,'HD-OLD','2026-11-25',2)",
                "INSERT INTO chi_tiet_hoa_don(invoice_id,line_no,description,quantity,unit_price_vnd,vat_pct) VALUES (45,1,'Dịch vụ',1,100000,8)",
                "INSERT INTO bo_dem_chung_tu(series,last_number) VALUES ('_RECORD_ID',100),('HD-2026',1)",
            ]:
                await c.execute(text(sql))
            await c.commit()
            await migrate(c, apply=False)
            await migrate(c, apply=True)
            summary = (
                (await c.execute(text("CALL sp_purchase_payment_summary(1,42)"))).mappings().one()
            )
            assert summary["net_paid"] == 80 and summary["amount_due"] == 20
            row = (
                (await c.execute(text("CALL sp_record_get('invoices',45,FALSE)"))).mappings().one()
            )
            data = json.loads(row["data"]) if isinstance(row["data"], str) else row["data"]
            assert data["totals"]["total_vnd"] == "108000.00"
            assert not any("attachment" in k for k in data)
            new_id = (
                await c.execute(
                    text("CALL sp_record_insert('products','SP-NEW','DRAFT',1,1,NULL,NULL,:data)"),
                    {
                        "data": json.dumps(
                            {
                                "name_vi": "Sản phẩm mới",
                                "country_code": "CN",
                                "unit": "Cái",
                                "active": True,
                            }
                        )
                    },
                )
            ).scalar_one()
            assert new_id == 42  # Có thể trùng số với ID đơn mua, vì là hai bảng khác nhau.
            assert (
                await c.execute(text("CALL sp_record_get('purchase_orders',42,FALSE)"))
            ).mappings().one()["code"] == "PO-OLD"
            await c.commit()
            await migrate(c, apply=True)
        print("PASS: 23 bảng; giữ ID/mã/số tiền/hóa đơn; AUTO_INCREMENT độc lập, chạy lặp an toàn.")
    finally:
        await engine.dispose()
        async with admin.begin() as c:
            await c.exec_driver_sql(f"DROP DATABASE IF EXISTS `{name}`")
        await admin.dispose()


if __name__ == "__main__":
    asyncio.run(main())
