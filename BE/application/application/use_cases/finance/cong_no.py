"""Sổ công nợ VND: mọi thay đổi cùng khách được tuần tự hóa bằng khóa khách hàng."""

import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal

from application.application.services.ho_so import customer_scope, load
from application.domain.models.finance.cong_no import utc
from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import Registry

ZERO = Decimal("0")
DEFAULT_POLICY = {
    "require_settlement_on_completion": True,
    "require_payment_before_delivery": False,
    "purchase_payment_pct": ZERO,
    "maker_checker_threshold": Decimal("100000000"),
}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def manager(actor):
    if actor["role"] not in {"ADMIN", "MANAGER"}:
        raise UseCaseError(403, "Chỉ ADMIN hoặc Quản lý được ghi nhận và duyệt tiền")


class Receivables:
    def __init__(self, store, actor):
        self.db = store
        self.actor = actor

    async def customer(self, customer_id):
        await customer_scope(self.db, customer_id, self.actor)
        # Giữ cả đơn lẫn tổng hạn mức khách ổn định đến commit.
        await self.db.customer(customer_id, lock=True)

    async def order(self, order_id):
        row = await self.db.get(Registry.PURCHASE, order_id)
        if row is None:
            raise UseCaseError(404, "Không tìm thấy đơn mua")
        await self.customer(row["customer_id"])
        return await load(self.db, Registry.PURCHASE, order_id, self.actor, write=True)

    async def audit(self, kind, record_id, action, data):
        await self.db.event(
            kind, record_id, self.actor["id"], action, json.loads(json.dumps(data, default=str))
        )

    async def policy(self, customer_id):
        saved = await self.db.one(
            "SELECT * FROM chinh_sach_cong_no WHERE customer_id=:id", id=customer_id
        )
        return saved or dict(DEFAULT_POLICY)

    async def set_policy(self, customer_id, body):
        manager(self.actor)
        await self.customer(customer_id)
        before = await self.policy(customer_id)
        await self.db.execute(
            "INSERT INTO chinh_sach_cong_no(customer_id,actor_id,require_settlement_on_completion,"
            "require_payment_before_delivery,purchase_payment_pct,maker_checker_threshold) "
            "VALUES(:id,:actor,:require_settlement_on_completion,:require_payment_before_delivery,"
            ":purchase_payment_pct,:maker_checker_threshold) ON DUPLICATE KEY UPDATE "
            "actor_id=:actor,require_settlement_on_completion=:require_settlement_on_completion,"
            "require_payment_before_delivery=:require_payment_before_delivery,"
            "purchase_payment_pct=:purchase_payment_pct,maker_checker_threshold=:maker_checker_threshold,"
            "updated_at=UTC_TIMESTAMP(6)",
            id=customer_id,
            actor=self.actor["id"],
            **body.model_dump(),
        )
        await self.audit(
            "financial_policy",
            customer_id,
            "POLICY",
            {"before": before, "after": body.model_dump(mode="json")},
        )
        return await self.policy(customer_id)

    async def exception(self, key, customer, order, kind, detail):
        await self.db.execute(
            "INSERT INTO ngoai_le_doi_soat(source_key,customer_id,order_id,kind,detail,owner_id) "
            "VALUES(:key,:customer,:order,:kind,:detail,:owner) ON DUPLICATE KEY UPDATE "
            "status='OPEN',detail=:detail,owner_id=COALESCE(owner_id,:owner),updated_at=UTC_TIMESTAMP(6)",
            key=key,
            customer=customer,
            order=order,
            kind=kind,
            detail=detail,
            owner=await self.db.scalar(
                "SELECT MIN(ma) FROM nguoi_dung WHERE vai_tro IN ('ADMIN','MANAGER') AND trang_thai='ACTIVE'"
            ),
        )

    async def post_charge(
        self, order, kind, amount, key, source, source_id, version, reason, nature
    ):
        if amount == 0:
            return
        existing = await self.db.one("SELECT * FROM khoan_phai_thu WHERE source_key=:key", key=key)
        if existing:
            if existing["order_id"] != order["id"] or existing["amount"] != amount:
                raise UseCaseError(409, "Nguồn khoản phải thu đã tồn tại với giá trị khác")
            return
        await self.db.execute(
            "INSERT INTO khoan_phai_thu(order_id,charge_type,amount,source_key,source_type,"
            "source_id,source_version,collection_nature,reason,actor_id,approved_by) "
            "VALUES(:order,:kind,:amount,:key,:source,:source_id,:version,:nature,:reason,:actor,:actor)",
            order=order["id"],
            kind=kind,
            amount=amount,
            key=key,
            source=source,
            source_id=source_id,
            version=version,
            nature=nature,
            reason=reason,
            actor=self.actor["id"],
        )
        await self.audit(
            "purchase_orders",
            order["id"],
            "CHARGE",
            {
                "type": kind,
                "amount": str(amount),
                "source": key,
                "reason": reason,
            },
        )

    async def sync_order(self, order):
        quote = order["data"].get("quote")
        if order["status"] in {"DRAFT", "CHECK_RATE", "QUOTED"} or not quote:
            return
        oid = order["id"]
        for kind, field, nature in (
            ("GOODS", "goods_vnd", "COLLECTION"),
            ("PURCHASE_SERVICE", "purchasing_fee_vnd", "SERVICE"),
            ("FREIGHT", "shipping_fee_vnd", "SERVICE"),
        ):
            await self.post_charge(
                order,
                kind,
                Decimal(quote[field]),
                f"QUOTE:{oid}:{kind}",
                "QUOTE",
                oid,
                "1",
                "Chốt báo giá",
                nature,
            )
        primary = await self.db.scalar(
            "SELECT shipment_id FROM ho_so WHERE entity='purchase_orders' AND id=:id", id=oid
        )
        if primary:
            await self.link_existing(order, primary)
        shipments = await self.db.rows(
            "SELECT s.shipment_id,o.phi_van_chuyen AS fee FROM lien_ket_van_chuyen s "
            "JOIN don_hang o ON o.ma=s.shipment_id WHERE s.purchase_id=:id ORDER BY s.shipment_id",
            id=oid,
        )
        if shipments:
            target = sum((s["fee"] for s in shipments), ZERO)
            current = await self.db.scalar(
                "SELECT COALESCE(SUM(amount),0) FROM khoan_phai_thu "
                "WHERE order_id=:id AND charge_type='FREIGHT' AND status='POSTED'",
                id=oid,
            )
            if target != current:
                # Mỗi thay đổi được ghi chênh lệch; bản cũ được giữ để kiểm toán.
                version = str(
                    await self.db.scalar(
                        "SELECT COUNT(*)+1 FROM khoan_phai_thu WHERE order_id=:id AND source_type='SHIPMENT'",
                        id=oid,
                    )
                )
                await self.post_charge(
                    order,
                    "ADJUSTMENT",
                    target - current,
                    f"FREIGHT:{oid}:{version}",
                    "SHIPMENT",
                    shipments[0]["shipment_id"],
                    version,
                    "Đối chiếu tổng cước vận chuyển thực tế",
                    "SERVICE",
                )
                # Dòng điều chỉnh được phân loại FREIGHT để lần đồng bộ tiếp theo không cộng lặp.
                await self.db.execute(
                    "UPDATE khoan_phai_thu SET charge_type='FREIGHT' WHERE source_key=:key",
                    key=f"FREIGHT:{oid}:{version}",
                )
        if order["status"] == "CANCELLED":
            total = await self.db.scalar(
                "SELECT COALESCE(SUM(amount),0) FROM khoan_phai_thu WHERE order_id=:id AND status='POSTED'",
                id=oid,
            )
            if total:
                await self.post_charge(
                    order,
                    "ADJUSTMENT",
                    -total,
                    f"CANCEL:{oid}",
                    "CANCEL",
                    oid,
                    "1",
                    "Hủy nghĩa vụ đơn mua",
                    "SERVICE",
                )

    async def link_existing(self, order, shipment_id):
        shipment = await self.db.shipment(shipment_id)
        if shipment is None or shipment["customer_id"] != order["customer_id"]:
            raise UseCaseError(422, "Vận chuyển phải thuộc cùng khách hàng")
        linked = await self.db.one(
            "SELECT * FROM lien_ket_van_chuyen WHERE shipment_id=:id FOR UPDATE", id=shipment_id
        )
        if linked and linked["purchase_id"] != order["id"]:
            raise UseCaseError(409, "Vận chuyển đã thuộc đơn mua khác")
        if not linked:
            await self.db.execute(
                "INSERT INTO lien_ket_van_chuyen(shipment_id,purchase_id) VALUES(:ship,:order)",
                ship=shipment_id,
                order=order["id"],
            )

    async def sync_legacy(self, customer_id):
        rows = await self.db.rows(
            "SELECT t.*,s.purchase_id FROM thanh_toan t JOIN don_hang d ON d.ma=t.ma_don_hang "
            "LEFT JOIN lien_ket_van_chuyen s ON s.shipment_id=t.ma_don_hang "
            "WHERE d.ma_khach_hang=:customer ORDER BY t.ma",
            customer=customer_id,
        )
        for row in rows:
            source = f"LEGACY:{row['ma']}"
            existing = await self.db.one(
                "SELECT * FROM giao_dich_tien WHERE legacy_id=:id", id=row["ma"]
            )
            if existing is None:
                # Source ID là khóa duy nhất; cùng giao dịch chỉ có một bản mirror.
                result = await self.db.execute(
                    "INSERT INTO giao_dich_tien(customer_id,transaction_type,amount,status,method,"
                    "reference_code,idempotency_key,legacy_id,payload_hash,actor_id,confirmed_by,reason,"
                    "occurred_at,confirmed_at) VALUES(:customer,:kind,:amount,'CONFIRMED',:method,"
                    ":reference,:key,:legacy,:hash,:actor,:actor,'Kế thừa thu/hoàn vận chuyển',:time,:time)",
                    customer=customer_id,
                    kind="RECEIPT" if row["loai_giao_dich"] == "PAYMENT" else "REFUND",
                    amount=row["so_tien"],
                    method=row["phuong_thuc"],
                    reference=row["ma_tham_chieu"],
                    key=source,
                    legacy=row["ma"],
                    hash=fingerprint({"legacy": row["ma"]}),
                    actor=row["nguoi_tao"],
                    time=row["ngay_tao"],
                )
                existing = {"id": result.lastrowid}
                await self.audit(
                    "financial_transaction",
                    existing["id"],
                    "IMPORT_LEGACY",
                    {"legacy_id": row["ma"]},
                )
            if row["purchase_id"]:
                await self.db.execute(
                    "INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) "
                    "VALUES(:payment,:order,:amount,:key,:actor) ON DUPLICATE KEY UPDATE request_key=request_key",
                    payment=existing["id"],
                    order=row["purchase_id"],
                    amount=row["so_tien"],
                    key=source,
                    actor=row["nguoi_tao"],
                )
                await self.db.execute(
                    "UPDATE ngoai_le_doi_soat SET status='RESOLVED',updated_at=UTC_TIMESTAMP(6) WHERE source_key=:key",
                    key=source,
                )
            else:
                await self.exception(
                    source,
                    customer_id,
                    None,
                    "LEGACY_UNLINKED",
                    "Thu cước chưa liên kết đơn mua, đang là tiền chưa phân bổ",
                )

    async def prepare(self, order_id):
        order = await self.order(order_id)
        await self.sync_order(order)
        await self.sync_legacy(order["customer_id"])
        return order

    async def balance(self, order_id):
        charges = await self.db.scalar(
            "SELECT COALESCE(SUM(amount),0) FROM khoan_phai_thu WHERE order_id=:id AND status='POSTED'",
            id=order_id,
        )
        totals = await self.db.one(
            "SELECT COALESCE(SUM(IF(t.transaction_type='RECEIPT',a.amount,0)),0) AS receipts,"
            "COALESCE(SUM(IF(t.transaction_type='REFUND',a.amount,0)),0) AS refunds,"
            "MAX(t.confirmed_at) AS last_payment_at FROM phan_bo_thanh_toan a "
            "JOIN giao_dich_tien t ON t.id=a.payment_id WHERE a.order_id=:id AND t.status='CONFIRMED'",
            id=order_id,
        )
        net = totals["receipts"] - totals["refunds"]
        return {
            "order_id": order_id,
            "currency": "VND",
            "total_receivable": charges,
            "receipts_allocated": totals["receipts"],
            "refunds_allocated": totals["refunds"],
            "net_collected": net,
            "balance_due": charges - net,
            "amount_outstanding": max(ZERO, charges - net),
            "credit_balance": max(ZERO, net - charges),
            "last_payment_at": totals["last_payment_at"],
        }

    async def pending(self, order_id):
        return await self.db.scalar(
            "SELECT (SELECT COUNT(*) FROM giao_dich_tien t JOIN ho_so h "
            "ON h.entity='purchase_orders' AND h.customer_id=t.customer_id "
            "WHERE h.id=:id AND t.transaction_type='REFUND' AND t.status='PENDING') + "
            "(SELECT COUNT(*) FROM khoan_phai_thu WHERE order_id=:id AND status='PENDING')",
            id=order_id,
        )

    async def customer_outstanding(self, customer_id):
        orders = await self.db.rows(
            "SELECT id FROM ho_so WHERE entity='purchase_orders' AND customer_id=:customer",
            customer=customer_id,
        )
        total = ZERO
        for row in orders:
            total += (await self.balance(row["id"]))["amount_outstanding"]
        return total

    async def valid_credit(self, order):
        approvals = await self.db.rows(
            "SELECT * FROM duyet_cong_no WHERE customer_id=:customer AND status='APPROVED' "
            "AND due_at>UTC_TIMESTAMP(6) AND (order_id IS NULL OR order_id=:id) ORDER BY due_at,id",
            customer=order["customer_id"],
            id=order["id"],
        )
        outstanding = (await self.balance(order["id"]))["amount_outstanding"]
        for approval in approvals:
            required = (
                outstanding
                if approval["order_id"]
                else await self.customer_outstanding(order["customer_id"])
            )
            if required <= approval["approved_limit"]:
                return approval
        return None

    async def summary(self, order_id):
        order = await self.prepare(order_id)
        result = await self.balance(order_id)
        credit = await self.valid_credit(order) if result["amount_outstanding"] else None
        expired = await self.db.scalar(
            "SELECT COUNT(*) FROM duyet_cong_no WHERE customer_id=:customer AND status='APPROVED' "
            "AND due_at<=UTC_TIMESTAMP(6) AND (order_id=:id OR order_id IS NULL)",
            customer=order["customer_id"],
            id=order_id,
        )
        pending = await self.pending(order_id)
        if pending:
            status = "REFUND_PENDING"
        elif result["balance_due"] < 0:
            status = "OVERPAID"
        elif result["balance_due"] == 0:
            status = "PAID"
        elif credit:
            status = "CREDIT_APPROVED"
        elif expired:
            status = "OVERDUE"
        elif result["net_collected"] > 0:
            status = "PARTIALLY_PAID"
        else:
            status = "UNPAID"
        shipments = await self.db.purchase_shipment(order_id)
        operational_ready = bool(
            shipments
            and shipments["status"] == "DELIVERED"
            and {"CN", "VN"}.issubset(shipments["visited_countries"])
        )
        tracking = await self.db.list(Registry.TRACKING, parent=order_id, limit=1)
        operational_ready = operational_ready and bool(tracking)
        policy = await self.policy(order["customer_id"])
        blocked = bool(
            policy["require_settlement_on_completion"]
            and result["amount_outstanding"]
            and not credit
        )
        result.update(
            financial_status=status,
            financially_settled=result["balance_due"] == 0 and pending == 0,
            operational_status=order["status"],
            pending_transactions=pending,
            credit_approval=credit,
            due_at=credit["due_at"]
            if credit
            else await self.db.scalar(
                "SELECT MIN(due_at) FROM duyet_cong_no WHERE customer_id=:customer AND status='APPROVED' "
                "AND (order_id=:id OR order_id IS NULL)",
                customer=order["customer_id"],
                id=order_id,
            ),
            policy=policy,
            completion_eligibility={
                "operational_ready": operational_ready,
                "financially_allowed": not blocked,
                "allowed": operational_ready and not blocked,
                "reason": "Còn công nợ chưa được duyệt" if blocked else None,
            },
            invoices=await self.db.rows(
                "SELECT a.*,h.code,h.status AS invoice_status FROM phan_bo_hoa_don a "
                "JOIN ho_so h ON h.entity='invoices' AND h.id=a.invoice_id "
                "WHERE a.order_id=:id AND a.status='ACTIVE'",
                id=order_id,
            ),
        )
        return result

    async def guard(self, order_id, stage):
        result = await self.summary(order_id)
        policy = result["policy"]
        if stage == "PURCHASED":
            required = result["total_receivable"] * Decimal(policy["purchase_payment_pct"]) / 100
            blocked = result["net_collected"] < required
        elif stage == "DELIVERED":
            blocked = policy["require_payment_before_delivery"] and result["amount_outstanding"] > 0
        else:
            blocked = (
                policy["require_settlement_on_completion"] and result["amount_outstanding"] > 0
            )
        if blocked and not result["credit_approval"]:
            raise UseCaseError(
                409,
                {
                    "message": "Chưa đủ điều kiện thanh toán. Thu thêm hoặc xin duyệt công nợ.",
                    "stage": stage,
                    "financial_summary": result,
                },
            )
        await self.audit(
            "purchase_orders",
            order_id,
            "FINANCIAL_GUARD",
            {
                "stage": stage,
                "balance_due": str(result["balance_due"]),
                "credit_approval_id": result["credit_approval"]["id"]
                if result["credit_approval"]
                else None,
            },
        )

    async def create_transaction(self, body):
        manager(self.actor)
        await self.customer(body.customer_id)
        if body.idempotency_key.upper().startswith("LEGACY:"):
            raise UseCaseError(422, "Tiền tố LEGACY dành cho đồng bộ vận chuyển")
        await self.sync_legacy(body.customer_id)
        payload = body.model_dump(mode="json")
        hashed = fingerprint(payload)
        existing = await self.db.one(
            "SELECT * FROM giao_dich_tien WHERE idempotency_key=:key", key=body.idempotency_key
        )
        if existing:
            if existing["payload_hash"] != hashed:
                raise UseCaseError(409, "idempotency_key đã dùng với nội dung khác")
            return existing
        if body.original_receipt_id:
            original = await self.db.one(
                "SELECT * FROM giao_dich_tien WHERE id=:id", id=body.original_receipt_id
            )
            if (
                not original
                or original["customer_id"] != body.customer_id
                or original["transaction_type"] != "RECEIPT"
            ):
                raise UseCaseError(422, "Khoản thu gốc phải thuộc cùng khách")
            if body.transaction_type != "REFUND":
                raise UseCaseError(422, "Chỉ khoản hoàn mới tham chiếu khoản thu gốc")
        result = await self.db.execute(
            "INSERT INTO giao_dich_tien(customer_id,transaction_type,amount,method,reference_code,"
            "idempotency_key,original_receipt_id,payload_hash,actor_id,reason,occurred_at) "
            "VALUES(:customer,:kind,:amount,:method,:reference,:key,:original,:hash,:actor,:reason,:time)",
            customer=body.customer_id,
            kind=body.transaction_type,
            amount=body.amount,
            method=body.method,
            reference=body.reference_code,
            key=body.idempotency_key,
            original=body.original_receipt_id,
            hash=hashed,
            actor=self.actor["id"],
            reason=body.reason,
            time=utc(body.occurred_at),
        )
        await self.audit("financial_transaction", result.lastrowid, "CREATE_PENDING", payload)
        return await self.db.one("SELECT * FROM giao_dich_tien WHERE id=:id", id=result.lastrowid)

    async def transaction(self, payment_id):
        row = await self.db.one("SELECT * FROM giao_dich_tien WHERE id=:id", id=payment_id)
        if row is None:
            raise UseCaseError(404, "Không tìm thấy giao dịch")
        await self.customer(row["customer_id"])
        return await self.db.one(
            "SELECT * FROM giao_dich_tien WHERE id=:id FOR UPDATE", id=payment_id
        )

    async def confirm(self, payment_id, allocations=None):
        manager(self.actor)
        payment = await self.transaction(payment_id)
        await self.sync_legacy(payment["customer_id"])
        if payment["status"] not in {"PENDING", "CONFIRMED"}:
            raise UseCaseError(409, "Giao dịch đã thất bại hoặc bị đảo")
        if payment["status"] == "PENDING":
            if payment["transaction_type"] == "REFUND":
                policy = await self.policy(payment["customer_id"])
                if (
                    payment["amount"] >= policy["maker_checker_threshold"]
                    and payment["actor_id"] == self.actor["id"]
                ):
                    raise UseCaseError(403, "Khoản hoàn vượt ngưỡng cần một quản lý khác xác nhận")
                cash = await self.db.scalar(
                    "SELECT COALESCE(SUM(IF(transaction_type='RECEIPT',amount,-amount)),0) "
                    "FROM giao_dich_tien WHERE customer_id=:id AND status='CONFIRMED'",
                    id=payment["customer_id"],
                )
                if payment["amount"] > cash:
                    raise UseCaseError(409, "Hoàn vượt tiền đã nhận của khách")
                if payment["original_receipt_id"]:
                    original = await self.transaction(payment["original_receipt_id"])
                    used = await self.db.scalar(
                        "SELECT COALESCE(SUM(amount),0) FROM giao_dich_tien WHERE original_receipt_id=:id "
                        "AND status='CONFIRMED'",
                        id=original["id"],
                    )
                    if (
                        original["status"] != "CONFIRMED"
                        or used + payment["amount"] > original["amount"]
                    ):
                        raise UseCaseError(409, "Hoàn vượt khoản thu gốc")
            await self.db.execute(
                "UPDATE giao_dich_tien SET status='CONFIRMED',confirmed_at=UTC_TIMESTAMP(6),confirmed_by=:actor WHERE id=:id",
                actor=self.actor["id"],
                id=payment_id,
            )
            await self.audit("financial_transaction", payment_id, "CONFIRM", {})
        if allocations:
            await self.allocate(payment_id, allocations)
        return await self.transaction(payment_id)

    async def allocate(self, payment_id, body):
        manager(self.actor)
        payment = await self.transaction(payment_id)
        if payment["status"] != "CONFIRMED":
            raise UseCaseError(409, "Chỉ phân bổ giao dịch đã xác nhận")
        if payment["legacy_id"]:
            raise UseCaseError(
                409, "Giao dịch cũ được phân bổ theo liên kết vận chuyển, không phân bổ lần hai"
            )
        key = body.idempotency_key
        previous = await self.db.rows(
            "SELECT order_id,amount FROM phan_bo_thanh_toan WHERE payment_id=:id AND request_key=:key",
            id=payment_id,
            key=key,
        )
        requested = {line.order_id: line.amount for line in body.allocations}
        if previous:
            if {row["order_id"]: row["amount"] for row in previous} != requested:
                raise UseCaseError(409, "Khóa phân bổ đã dùng với nội dung khác")
            return previous
        used = await self.db.scalar(
            "SELECT COALESCE(SUM(amount),0) FROM phan_bo_thanh_toan WHERE payment_id=:id",
            id=payment_id,
        )
        if used + sum(requested.values()) > payment["amount"]:
            raise UseCaseError(409, "Phân bổ vượt số tiền giao dịch")
        for oid, amount in sorted(requested.items()):
            target = await self.db.get(Registry.PURCHASE, oid)
            if not target or target["customer_id"] != payment["customer_id"]:
                raise UseCaseError(422, "Không phân bổ tiền giữa hai khách khác nhau")
            await self.prepare(oid)
            if (
                payment["transaction_type"] == "REFUND"
                and amount > (await self.balance(oid))["net_collected"]
            ):
                raise UseCaseError(409, "Hoàn phân bổ vượt số đã thu ròng của đơn")
            await self.db.execute(
                "INSERT INTO phan_bo_thanh_toan(payment_id,order_id,amount,request_key,actor_id) "
                "VALUES(:payment,:order,:amount,:key,:actor)",
                payment=payment_id,
                order=oid,
                amount=amount,
                key=key,
                actor=self.actor["id"],
            )
        await self.audit(
            "financial_transaction", payment_id, "ALLOCATE", body.model_dump(mode="json")
        )
        return await self.db.rows(
            "SELECT * FROM phan_bo_thanh_toan WHERE payment_id=:id", id=payment_id
        )

    async def change_transaction(self, payment_id, action, reason):
        manager(self.actor)
        payment = await self.transaction(payment_id)
        target = "FAILED" if action == "fail" else "REVERSED"
        if payment["status"] == target:
            return payment
        if payment["legacy_id"]:
            raise UseCaseError(409, "Giao dịch vận chuyển cũ cần hoàn bằng /payments/refunds")
        if action == "fail" and payment["status"] != "PENDING":
            raise UseCaseError(409, "Chỉ đánh dấu thất bại khi đang chờ")
        if action == "reverse" and payment["status"] != "CONFIRMED":
            raise UseCaseError(409, "Chỉ đảo giao dịch đã xác nhận")
        if payment["transaction_type"] == "RECEIPT" and action == "reverse":
            refunds = await self.db.scalar(
                "SELECT COUNT(*) FROM giao_dich_tien WHERE original_receipt_id=:id AND status='CONFIRMED'",
                id=payment_id,
            )
            if refunds:
                raise UseCaseError(409, "Cần xử lý khoản hoàn liên quan trước khi đảo thu")
            allocated = await self.db.rows(
                "SELECT order_id,SUM(amount) AS amount FROM phan_bo_thanh_toan WHERE payment_id=:id GROUP BY order_id",
                id=payment_id,
            )
            for row in allocated:
                if (await self.balance(row["order_id"]))["net_collected"] < row["amount"]:
                    raise UseCaseError(409, "Đảo khoản thu sẽ vượt số thu ròng của đơn")
            cash = await self.db.scalar(
                "SELECT COALESCE(SUM(IF(transaction_type='RECEIPT',amount,-amount)),0) FROM giao_dich_tien WHERE customer_id=:id AND status='CONFIRMED'",
                id=payment["customer_id"],
            )
            if payment["amount"] > cash:
                raise UseCaseError(409, "Đảo khoản thu sẽ làm tiền khách âm")
        await self.db.execute(
            "UPDATE giao_dich_tien SET status=:status,reversed_at=UTC_TIMESTAMP(6) WHERE id=:id",
            status=target,
            id=payment_id,
        )
        await self.audit(
            "financial_transaction",
            payment_id,
            action.upper(),
            {"reason": reason, "before": payment["status"], "after": target},
        )
        return await self.transaction(payment_id)

    async def adjustment(self, order_id, body):
        manager(self.actor)
        order = await self.prepare(order_id)
        policy = await self.policy(order["customer_id"])
        key = f"ADJUST:{body.idempotency_key}"
        old = await self.db.one("SELECT * FROM khoan_phai_thu WHERE source_key=:key", key=key)
        if old:
            if any(
                (
                    old["order_id"] != order_id,
                    old["amount"] != body.amount,
                    old["reason"] != body.reason,
                    old["charge_type"] != body.charge_type,
                    old["collection_nature"] != body.collection_nature,
                )
            ):
                raise UseCaseError(409, "Khóa điều chỉnh đã dùng với nội dung khác")
            return old
        status = (
            "PENDING"
            if body.amount < 0 and abs(body.amount) >= policy["maker_checker_threshold"]
            else "POSTED"
        )
        if (
            status == "POSTED"
            and (await self.balance(order_id))["total_receivable"] + body.amount < 0
        ):
            raise UseCaseError(409, "Điều chỉnh làm tổng phải thu âm")
        result = await self.db.execute(
            "INSERT INTO khoan_phai_thu(order_id,charge_type,amount,source_key,source_type,source_id,"
            "source_version,collection_nature,reason,status,actor_id) "
            "VALUES(:order,:kind,:amount,:key,'MANUAL',:order,'1',:nature,:reason,:status,:actor)",
            order=order_id,
            kind=body.charge_type,
            amount=body.amount,
            key=key,
            nature=body.collection_nature,
            reason=body.reason,
            status=status,
            actor=self.actor["id"],
        )
        await self.audit("purchase_orders", order_id, "ADJUSTMENT", body.model_dump(mode="json"))
        return await self.db.one("SELECT * FROM khoan_phai_thu WHERE id=:id", id=result.lastrowid)

    async def approve_adjustment(self, order_id, charge_id):
        manager(self.actor)
        await self.prepare(order_id)
        row = await self.db.one(
            "SELECT * FROM khoan_phai_thu WHERE id=:id AND order_id=:order",
            id=charge_id,
            order=order_id,
        )
        if not row:
            raise UseCaseError(404, "Không tìm thấy điều chỉnh")
        if row["status"] == "POSTED":
            return row
        if row["status"] != "PENDING" or row["actor_id"] == self.actor["id"]:
            raise UseCaseError(403, "Cần quản lý khác duyệt điều chỉnh")
        if (await self.balance(order_id))["total_receivable"] + row["amount"] < 0:
            raise UseCaseError(409, "Điều chỉnh làm tổng phải thu âm")
        await self.db.execute(
            "UPDATE khoan_phai_thu SET status='POSTED',approved_by=:actor WHERE id=:id",
            actor=self.actor["id"],
            id=charge_id,
        )
        await self.audit(
            "purchase_orders", order_id, "APPROVE_ADJUSTMENT", {"charge_id": charge_id}
        )
        return await self.db.one("SELECT * FROM khoan_phai_thu WHERE id=:id", id=charge_id)

    async def request_credit(self, body):
        await self.customer(body.customer_id)
        if body.order_id:
            order = await self.prepare(body.order_id)
            if order["customer_id"] != body.customer_id:
                raise UseCaseError(422, "Đơn công nợ phải thuộc khách")
        if utc(body.due_at) <= datetime.now(timezone.utc).replace(tzinfo=None):
            raise UseCaseError(422, "Hạn thanh toán phải ở tương lai")
        hashed = fingerprint(body.model_dump(mode="json"))
        old = await self.db.one(
            "SELECT * FROM duyet_cong_no WHERE request_key=:key", key=body.idempotency_key
        )
        if old:
            if old["payload_hash"] != hashed:
                raise UseCaseError(409, "Khóa đề nghị đã dùng với nội dung khác")
            return old
        result = await self.db.execute(
            "INSERT INTO duyet_cong_no(customer_id,order_id,order_entity,approved_limit,due_at,"
            "reason,request_key,payload_hash,actor_id) VALUES(:customer,:order,:entity,:limit,:due,:reason,:key,:hash,:actor)",
            customer=body.customer_id,
            order=body.order_id,
            entity="purchase_orders" if body.order_id else None,
            limit=body.approved_limit,
            due=utc(body.due_at),
            reason=body.reason,
            key=body.idempotency_key,
            hash=hashed,
            actor=self.actor["id"],
        )
        await self.audit(
            "credit_approval", result.lastrowid, "REQUEST", body.model_dump(mode="json")
        )
        return await self.db.one("SELECT * FROM duyet_cong_no WHERE id=:id", id=result.lastrowid)

    async def credit_action(self, approval_id, action, reason):
        manager(self.actor)
        row = await self.db.one("SELECT * FROM duyet_cong_no WHERE id=:id", id=approval_id)
        if row is None:
            raise UseCaseError(404, "Không tìm thấy đề nghị công nợ")
        await self.customer(row["customer_id"])
        target = "APPROVED" if action == "approve" else "REVOKED"
        if row["status"] == target:
            return row
        if action == "approve" and (
            row["status"] != "PENDING"
            or datetime.fromisoformat(row["due_at"]) <= datetime.now(timezone.utc)
        ):
            raise UseCaseError(409, "Đề nghị không còn chờ duyệt hoặc đã hết hạn")
        await self.db.execute(
            "UPDATE duyet_cong_no SET status=:status,approver_id=:actor,approved_at=UTC_TIMESTAMP(6) WHERE id=:id",
            status=target,
            actor=self.actor["id"],
            id=approval_id,
        )
        await self.audit("credit_approval", approval_id, action.upper(), {"reason": reason})
        return await self.db.one("SELECT * FROM duyet_cong_no WHERE id=:id", id=approval_id)

    async def invoice_allocations(self, invoice_id, body=None):
        invoice = await load(self.db, Registry.INVOICE, invoice_id, self.actor)
        await self.customer(invoice["customer_id"])
        invoice = await load(self.db, Registry.INVOICE, invoice_id, self.actor, write=True)
        if body:
            manager(self.actor)
            if invoice["status"] == "CANCELLED":
                raise UseCaseError(409, "Hóa đơn đã hủy")
            previous = await self.db.rows(
                "SELECT * FROM phan_bo_hoa_don WHERE invoice_id=:id AND request_key=:key",
                id=invoice_id,
                key=body.idempotency_key,
            )
            requested = {line.order_id: line.amount for line in body.allocations}
            if previous:
                if {r["order_id"]: r["amount"] for r in previous} != requested or any(
                    r["collection_nature"] != body.collection_nature for r in previous
                ):
                    raise UseCaseError(409, "Khóa gắn hóa đơn đã dùng với nội dung khác")
            else:
                used = await self.db.scalar(
                    "SELECT COALESCE(SUM(amount),0) FROM phan_bo_hoa_don WHERE invoice_id=:id AND status='ACTIVE'",
                    id=invoice_id,
                )
                if used + sum(requested.values()) > Decimal(invoice["data"]["totals"]["total_vnd"]):
                    raise UseCaseError(409, "Phân bổ vượt tổng hóa đơn")
                for oid, amount in sorted(requested.items()):
                    target = await self.db.get(Registry.PURCHASE, oid)
                    if not target or target["customer_id"] != invoice["customer_id"]:
                        raise UseCaseError(422, "Hóa đơn và đơn mua phải cùng khách")
                    await self.prepare(oid)
                    await self.db.execute(
                        "INSERT INTO phan_bo_hoa_don(invoice_id,order_id,amount,collection_nature,request_key,actor_id) "
                        "VALUES(:invoice,:order,:amount,:nature,:key,:actor)",
                        invoice=invoice_id,
                        order=oid,
                        amount=amount,
                        nature=body.collection_nature,
                        key=body.idempotency_key,
                        actor=self.actor["id"],
                    )
                await self.audit(
                    "invoices", invoice_id, "ALLOCATE_ORDERS", body.model_dump(mode="json")
                )
        return await self.db.rows(
            "SELECT * FROM phan_bo_hoa_don WHERE invoice_id=:id ORDER BY id", id=invoice_id
        )

    async def customer_report(self, customer_id):
        await self.customer(customer_id)
        await self.sync_legacy(customer_id)
        rows = await self.db.rows(
            "SELECT id FROM ho_so WHERE entity='purchase_orders' AND customer_id=:id ORDER BY id",
            id=customer_id,
        )
        items = [await self.summary(row["id"]) for row in rows]
        cash = await self.db.one(
            "SELECT COALESCE(SUM(IF(transaction_type='RECEIPT',amount,-amount)),0) AS net "
            "FROM giao_dich_tien WHERE customer_id=:id AND status='CONFIRMED'",
            id=customer_id,
        )
        allocated = sum((item["net_collected"] for item in items), ZERO)
        return {
            "customer_id": customer_id,
            "currency": "VND",
            "orders": items,
            "amount_outstanding": sum((item["amount_outstanding"] for item in items), ZERO),
            "overdue_amount": sum(
                (
                    item["amount_outstanding"]
                    for item in items
                    if item["financial_status"] == "OVERDUE"
                ),
                ZERO,
            ),
            "credit_balance": sum((item["credit_balance"] for item in items), ZERO),
            "unapplied_credit": cash["net"] - allocated,
            "credit_approvals": await self.db.rows(
                "SELECT * FROM duyet_cong_no WHERE customer_id=:id ORDER BY id DESC", id=customer_id
            ),
        }

    async def reconcile(self, customer_id=None):
        manager(self.actor)
        customers = await self.db.rows(
            "SELECT ma AS id FROM khach_hang WHERE (:customer IS NULL OR ma=:customer) ORDER BY ma",
            customer=customer_id,
        )
        for row in customers:
            report = await self.customer_report(row["id"])
            for order in report["orders"]:
                if (
                    order["operational_status"] == "COMPLETED"
                    and order["amount_outstanding"]
                    and not order["credit_approval"]
                ):
                    await self.exception(
                        f"UNPAID:{order['order_id']}",
                        row["id"],
                        order["order_id"],
                        "COMPLETED_UNPAID",
                        "Đơn vận hành hoàn tất còn công nợ",
                    )
                else:
                    await self.db.execute(
                        "UPDATE ngoai_le_doi_soat SET status='RESOLVED' WHERE source_key=:key",
                        key=f"UNPAID:{order['order_id']}",
                    )
            if report["unapplied_credit"] != 0:
                await self.exception(
                    f"UNAPPLIED:{row['id']}",
                    row["id"],
                    None,
                    "UNAPPLIED",
                    "Tiền chưa phân bổ, cần quản lý đối chiếu",
                )
            else:
                await self.db.execute(
                    "UPDATE ngoai_le_doi_soat SET status='RESOLVED' WHERE source_key=:key",
                    key=f"UNAPPLIED:{row['id']}",
                )
        await self.db.execute(
            "UPDATE ngoai_le_doi_soat SET status='RESOLVED' WHERE kind='LEGACY_MISMATCH' "
            "AND (:customer IS NULL OR customer_id=:customer)",
            customer=customer_id,
        )
        mismatches = await self.db.rows(
            "SELECT t.ma AS id,d.ma_khach_hang AS customer_id,l.purchase_id "
            "FROM thanh_toan t JOIN don_hang d ON d.ma=t.ma_don_hang "
            "LEFT JOIN giao_dich_tien g ON g.legacy_id=t.ma "
            "LEFT JOIN lien_ket_van_chuyen l ON l.shipment_id=t.ma_don_hang "
            "WHERE (:customer IS NULL OR d.ma_khach_hang=:customer) AND "
            "(g.id IS NULL OR g.amount<>t.so_tien OR g.status<>'CONFIRMED' OR "
            "(l.purchase_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM phan_bo_thanh_toan a "
            "WHERE a.payment_id=g.id AND a.order_id=l.purchase_id AND a.amount=t.so_tien)))",
            customer=customer_id,
        )
        for row in mismatches:
            await self.exception(
                f"MISMATCH:{row['id']}",
                row["customer_id"],
                row["purchase_id"],
                "LEGACY_MISMATCH",
                "Giao dịch gốc khác với sổ hoặc phân bổ, cần đối chiếu",
            )
        items = await self.db.rows(
            "SELECT * FROM ngoai_le_doi_soat WHERE status='OPEN' AND (:customer IS NULL OR customer_id=:customer) ORDER BY source_key",
            customer=customer_id,
        )
        return {
            "exceptions": items,
            "metrics": {
                "open_exceptions": len(items),
                "legacy_mismatches": len(mismatches),
                "pending_transactions": await self.db.scalar(
                    "SELECT COUNT(*) FROM giao_dich_tien WHERE status='PENDING'"
                ),
                "unallocated_receipts": await self.db.scalar(
                    "SELECT COUNT(*) FROM giao_dich_tien t WHERE t.status='CONFIRMED' AND t.transaction_type='RECEIPT' "
                    "AND t.amount>(SELECT COALESCE(SUM(a.amount),0) FROM phan_bo_thanh_toan a WHERE a.payment_id=t.id)"
                ),
            },
        }

    async def sync_shipping(self, shipment_id):
        shipment = await self.db.shipment(shipment_id)
        if not shipment:
            raise UseCaseError(404, "Không tìm thấy đơn vận chuyển")
        await self.customer(shipment["customer_id"])
        orders = await self.db.rows(
            "SELECT h.id FROM ho_so h WHERE h.entity='purchase_orders' "
            "AND (h.shipment_id=:id OR EXISTS(SELECT 1 FROM lien_ket_van_chuyen l "
            "WHERE l.purchase_id=h.id AND l.shipment_id=:id))",
            id=shipment_id,
        )
        for order in orders:
            await self.prepare(order["id"])
        await self.sync_legacy(shipment["customer_id"])

    async def guard_shipping(self, shipment_id):
        await self.sync_shipping(shipment_id)
        orders = await self.db.rows(
            "SELECT purchase_id FROM lien_ket_van_chuyen WHERE shipment_id=:id", id=shipment_id
        )
        for order in orders:
            await self.guard(order["purchase_id"], "DELIVERED")

    async def guard_package(self, package_id):
        row = await self.db.one(
            "SELECT ma_don_hang AS shipment_id FROM kien_hang WHERE ma=:id", id=package_id
        )
        if row:
            await self.guard_shipping(row["shipment_id"])
