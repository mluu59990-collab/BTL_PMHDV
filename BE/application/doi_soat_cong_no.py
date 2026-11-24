"""Backfill/đối soát lặp lại an toàn. Chạy từ BE, không in bí mật kết nối."""

import argparse
import asyncio
import json

from application.application.use_cases.finance.cong_no import Receivables
from application.infrastructure.db.cong_no import ReceivableStore
from application.infrastructure.db.phien_ket_noi import SessionLocal


async def reconcile(actor_id, customer_id, dry_run):
    async with SessionLocal() as session:
        store = ReceivableStore(session)
        actor = await store.one(
            "SELECT ma AS id,vai_tro AS role FROM nguoi_dung "
            "WHERE ma=:id AND trang_thai='ACTIVE' AND vai_tro IN ('ADMIN','MANAGER')",
            id=actor_id,
        )
        if not actor:
            raise SystemExit("Cần --actor-id của ADMIN hoặc Quản lý đang hoạt động")
        result = await Receivables(store, actor).reconcile(customer_id)
        if dry_run:
            await session.rollback()
        else:
            await session.commit()
        print(json.dumps({"dry_run": dry_run, **result}, ensure_ascii=False, default=str, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Đối soát và kế thừa tiền vận chuyển vào sổ công nợ"
    )
    parser.add_argument("--actor-id", required=True, type=int)
    parser.add_argument("--customer-id", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    asyncio.run(reconcile(args.actor_id, args.customer_id, args.dry_run))
