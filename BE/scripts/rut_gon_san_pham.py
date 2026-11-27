"""Bỏ các cột sản phẩm sau khi view và thủ tục đã được cập nhật."""

import tempfile
from pathlib import Path

from ho_tro_chuyen_db import save_backup

REMOVED_PRODUCT_FIELDS = ("description", "packaging", "clearance_date", "label", "brand")


async def drop_unused_product_columns(conn):
    columns = (await conn.exec_driver_sql("SHOW COLUMNS FROM san_pham")).scalars().all()
    removed = [field for field in REMOVED_PRODUCT_FIELDS if field in columns]
    if not removed:
        return
    selected = ", ".join(removed)
    condition = " OR ".join(f"{field} IS NOT NULL" for field in removed)
    rows = await conn.exec_driver_sql(f"SELECT id, {selected} FROM san_pham WHERE {condition}")
    saved = [dict(row) for row in rows.mappings()]
    if saved:
        path = save_backup({"san_pham": saved}, Path(tempfile.gettempdir()) / "cms_product_backup")
        print(f"Đã sao lưu các giá trị cũ tại {path}")
    drops = ", ".join(f"DROP COLUMN {field}" for field in removed)
    await conn.exec_driver_sql(f"ALTER TABLE san_pham {drops}")
