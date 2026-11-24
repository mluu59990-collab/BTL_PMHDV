"""Ma trận tài chính qua Gateway → Backend → MySQL dùng một lần."""

import asyncio
import os
from decimal import Decimal
from uuid import uuid4

from check_cms import main
from sqlalchemy import text


def money(value):
    return Decimal(str(value))


async def scenarios(check, customer, sku, users, database):
    test_count = 0

    async def purchase(customer_id=customer):
        body = {
            "customer_id": customer_id,
            "kind": "QUOTE",
            "items": [{"name": "Hàng demo", "quantity": 1, "unit_price_cny": "800"}],
        }
        oid = (await check("POST", "/purchasing/orders", 201, "sale", json=body)).json()["id"]
        path = f"/purchasing/orders/{oid}"
        await check(
            "PUT",
            path + "/quote",
            200,
            "sale",
            json={
                "cny_to_vnd": "25000",
                "purchasing_fee_vnd": "600000",
                "shipping_fee_vnd": "1400000",
            },
        )
        await check("PATCH", path + "/status", 200, "sale", json={"status": "SUBMITTED"})
        return oid

    async def summary(oid):
        return (
            await check("GET", f"/purchasing/orders/{oid}/financial-summary", 200, "sale")
        ).json()

    async def receipt(amount, oid=None, kind="RECEIPT", original=None):
        key = uuid4().hex
        body = {
            "customer_id": customer,
            "transaction_type": kind,
            "amount": str(amount),
            "method": "BANK_TRANSFER",
            "reference_code": key,
            "idempotency_key": key,
            "occurred_at": "2026-11-24T00:00:00Z",
            "reason": "Đối chiếu kiểm thử",
        }
        if original:
            body["original_receipt_id"] = original
        created = (await check("POST", "/finance/transactions", 201, "manager", json=body)).json()
        retry = (await check("POST", "/finance/transactions", 201, "manager", json=body)).json()
        assert retry["id"] == created["id"]
        await check(
            "POST",
            "/finance/transactions",
            409,
            "manager",
            json={**body, "amount": str(money(amount) + 1)},
        )
        if oid:
            await confirm(created["id"], oid, amount)
        return created["id"]

    async def confirm(pid, oid, amount):
        body = {
            "idempotency_key": uuid4().hex,
            "allocations": [{"order_id": oid, "amount": str(amount)}],
        }
        await check("POST", f"/finance/transactions/{pid}/confirm", 200, "manager", json=body)
        await check("POST", f"/finance/transactions/{pid}/confirm", 200, "manager", json=body)

    async def shipment(oid, fee=None):
        await check(
            "PATCH", f"/purchasing/orders/{oid}/status", 200, "sale", json={"status": "PURCHASED"}
        )
        return (
            await check(
                "POST",
                f"/purchasing/orders/{oid}/shipment",
                201,
                "sale",
                json={
                    "recipient_name": "An",
                    "recipient_phone": "0901234567",
                    "recipient_address": "HN",
                },
            )
        ).json()["id"]

    async def deliver(sid):
        await check("PATCH", f"/orders/{sid}/status", 200, "sale", json={"status": "CONFIRMED"})
        item = (await check("GET", f"/orders/{sid}", 200, "sale")).json()["items"][0]["id"]
        package = (
            await check(
                "POST",
                "/packages",
                201,
                "manager",
                json={
                    "order_id": sid,
                    "weight_kg": "1",
                    "length_cm": "1",
                    "width_cm": "1",
                    "height_cm": "1",
                    "items": [{"order_item_id": item, "quantity": 1}],
                },
            )
        ).json()["id"]
        for code in ("CN", "VN"):
            wid = (
                await check(
                    "POST",
                    "/warehouses",
                    201,
                    "manager",
                    json={
                        "warehouse_code": code + uuid4().hex[:8],
                        "name": code,
                        "address": code,
                        "country_code": code,
                    },
                )
            ).json()["id"]
            await check(
                "PATCH",
                f"/packages/{package}/status",
                200,
                "manager",
                json={"status": "IN_WAREHOUSE", "warehouse_id": wid},
            )
            await check(
                "PATCH",
                f"/packages/{package}/status",
                200,
                "manager",
                json={"status": "IN_TRANSIT"},
            )
        return package

    oid = await purchase()
    sid = await shipment(oid)
    await check("PATCH", f"/orders/{sid}/status", 200, "sale", json={"status": "CONFIRMED"})
    first = await receipt("10000000", oid)
    await receipt("10600000", oid)
    # Cước cũ chỉ nhập một lần, vẫn kế thừa vào công nợ chung.
    old = (
        await check(
            "POST",
            "/payments",
            201,
            "manager",
            json={
                "order_id": sid,
                "amount": "500000",
                "method": "CASH",
                "reference_code": "LEGACY-500K",
            },
        )
    ).json()
    for _ in range(3):
        data = await summary(oid)
        assert money(data["balance_due"]) == Decimal("900000")
    transactions = (
        await check("GET", f"/finance/transactions?customer_id={customer}", 200, "sale")
    ).json()["items"]
    assert len([r for r in transactions if r["legacy_id"] == old["id"]]) == 1
    assert money(data["receipts_allocated"]) == Decimal("21100000")
    test_count += 2  # T01/T02

    oid2, oid3 = await purchase(), await purchase()
    split = await receipt("30000000")
    await check("POST", f"/finance/transactions/{split}/confirm", 200, "manager")
    allocation = {
        "idempotency_key": "MULTI-30M",
        "allocations": [
            {"order_id": oid2, "amount": "18000000"},
            {"order_id": oid3, "amount": "12000000"},
        ],
    }
    await check(
        "POST", f"/finance/transactions/{split}/allocations", 200, "manager", json=allocation
    )
    assert money((await summary(oid2))["receipts_allocated"]) == Decimal("18000000")
    test_count += 1

    concurrent = await receipt("10000000")
    await check("POST", f"/finance/transactions/{concurrent}/confirm", 200, "manager")
    results = await asyncio.gather(
        *[
            check(
                "POST",
                f"/finance/transactions/{concurrent}/allocations",
                (200, 409),
                "manager",
                json={
                    "idempotency_key": "RACE-" + str(i),
                    "allocations": [{"order_id": oid2, "amount": "8000000"}],
                },
            )
            for i in range(2)
        ]
    )
    assert sorted(r.status_code for r in results) == [200, 409]
    test_count += 1

    waiting = await receipt("500000")
    before = (await summary(oid))["net_collected"]
    assert (await summary(oid))["net_collected"] == before
    pending_refund = await receipt("200000", kind="REFUND", original=first)
    assert money((await summary(oid))["refunds_allocated"]) == 0
    assert (
        not (await summary(oid2))["financially_settled"]
        or (await summary(oid2))["pending_transactions"] > 0
    )
    await confirm(pending_refund, oid, "200000")
    assert money((await summary(oid))["balance_due"]) == Decimal("1100000")
    test_count += 3  # T08/T09/T15

    await check(
        "POST",
        f"/purchasing/orders/{oid}/tracking",
        201,
        "sale",
        json={
            "tracking_code": "TRACK-" + str(oid),
            "carrier": "Demo",
            "status": "DISPATCHED",
            "occurred_at": "2026-11-24T00:00:00Z",
        },
    )
    package = await deliver(sid)
    # Chính sách chặn giao độc lập.
    await check(
        "PUT",
        f"/customers/{customer}/financial-policy",
        200,
        "manager",
        json={"require_payment_before_delivery": True},
    )
    await check(
        "PATCH", f"/packages/{package}/status", 409, "manager", json={"status": "DELIVERED"}
    )
    await check("PUT", f"/customers/{customer}/financial-policy", 200, "manager", json={})
    await check(
        "PATCH", f"/packages/{package}/status", 200, "manager", json={"status": "DELIVERED"}
    )
    await check(
        "PATCH", f"/purchasing/orders/{oid}/status", 409, "sale", json={"status": "COMPLETED"}
    )
    await check("POST", f"/purchasing/orders/{oid}/complete", 409, "sale")
    test_count += 2  # T05/T14

    credit_body = {
        "customer_id": customer,
        "order_id": oid,
        "approved_limit": "1100000",
        "due_at": "2030-12-31T00:00:00Z",
        "reason": "Trả sau",
        "idempotency_key": "CREDIT-1",
    }
    credit = (
        await check("POST", "/finance/credit-approvals", 201, "sale", json=credit_body)
    ).json()["id"]
    await check(
        "POST",
        f"/finance/credit-approvals/{credit}/approve",
        403,
        "sale",
        json={"reason": "Tự duyệt"},
    )
    await check(
        "POST",
        f"/finance/credit-approvals/{credit}/approve",
        200,
        "manager",
        json={"reason": "Đồng ý"},
    )
    assert (await summary(oid))["financial_status"] == "CREDIT_APPROVED"
    async with database.begin() as conn:
        await conn.execute(
            text("UPDATE duyet_cong_no SET due_at='2020-01-01' WHERE id=:id"), {"id": credit}
        )
    assert (await summary(oid))["financial_status"] == "OVERDUE"
    await check("POST", f"/purchasing/orders/{oid}/complete", 409, "sale")
    async with database.begin() as conn:
        await conn.execute(
            text("UPDATE duyet_cong_no SET due_at='2030-01-01',approved_limit=1 WHERE id=:id"),
            {"id": credit},
        )
    await check("POST", f"/purchasing/orders/{oid}/complete", 409, "sale")
    async with database.begin() as conn:
        await conn.execute(
            text("UPDATE duyet_cong_no SET approved_limit=1100000 WHERE id=:id"), {"id": credit}
        )
    await check("POST", f"/purchasing/orders/{oid}/complete", 200, "sale")
    assert money((await summary(oid))["balance_due"]) == Decimal("1100000")
    test_count += 2  # T06/T07

    # T10: hai vận chuyển, cước tổng 1.4m + .2m, tiền hàng giữ đúng 20m.
    extra = (
        await check(
            "POST",
            "/orders",
            201,
            "sale",
            json={
                "customer_id": customer,
                "recipient_name": "An",
                "recipient_phone": "0901234567",
                "recipient_address": "HN",
                "shipping_fee": "200000",
                "items": [{"name": "Hàng", "quantity": 1}],
            },
        )
    ).json()["id"]
    await shipment(oid3)
    await check(
        "POST", f"/purchasing/orders/{oid3}/shipments", 201, "sale", json={"shipment_id": extra}
    )
    charges = (await check("GET", f"/purchasing/orders/{oid3}/charges", 200, "sale")).json()[
        "items"
    ]
    assert sum(money(c["amount"]) for c in charges if c["charge_type"] == "GOODS") == Decimal(
        "20000000"
    )
    assert sum(money(c["amount"]) for c in charges if c["charge_type"] == "FREIGHT") == Decimal(
        "1600000"
    )
    version = {"shipment_id": extra, "amount": "400000", "version": "V02", "reason": "Cước thực tế"}
    await check(
        "POST", f"/purchasing/orders/{oid3}/freight-finalizations", 200, "manager", json=version
    )
    await check(
        "POST", f"/purchasing/orders/{oid3}/freight-finalizations", 200, "manager", json=version
    )
    assert money((await summary(oid3))["total_receivable"]) == Decimal("22400000")
    test_count += 2  # T10/T11

    # Hóa đơn nhiều đơn, nhiều hóa đơn một đơn; không làm tăng tiền đã thu.
    invoice_customer = (
        await check("GET", f"/documents/invoice-customers?customer_id={customer}", 200, "sale")
    ).json()["items"][0]["id"]
    contract = (
        await check(
            "GET", f"/documents/contracts?invoice_customer_id={invoice_customer}", 200, "sale"
        )
    ).json()["items"]
    archived = next(c["id"] for c in contract if c["status"] == "ARCHIVED")
    invoice = (
        await check(
            "POST",
            "/documents/invoices",
            201,
            "sale",
            json={
                "contract_id": archived,
                "items": [
                    {
                        "description": "Phí dịch vụ",
                        "quantity": 1,
                        "unit_price_vnd": "1000000",
                        "vat_pct": "10",
                    }
                ],
            },
        )
    ).json()["id"]
    before = (await summary(oid))["net_collected"]
    link = {
        "idempotency_key": "INV-TWO",
        "collection_nature": "SERVICE",
        "allocations": [
            {"order_id": oid, "amount": "500000"},
            {"order_id": oid3, "amount": "600000"},
        ],
    }
    await check(
        "POST", f"/documents/invoices/{invoice}/order-allocations", 201, "manager", json=link
    )
    await check(
        "POST", f"/documents/invoices/{invoice}/order-allocations", 201, "manager", json=link
    )
    await check(
        "POST",
        f"/documents/invoices/{invoice}/order-allocations",
        409,
        "manager",
        json={**link, "idempotency_key": "INV-OVER"},
    )
    second_invoice = (
        await check(
            "POST",
            "/documents/invoices",
            201,
            "sale",
            json={
                "contract_id": archived,
                "items": [
                    {
                        "description": "Phí thêm",
                        "quantity": 1,
                        "unit_price_vnd": "100000",
                        "vat_pct": "0",
                    }
                ],
            },
        )
    ).json()["id"]
    await check(
        "POST",
        f"/documents/invoices/{second_invoice}/order-allocations",
        201,
        "manager",
        json={
            "idempotency_key": "INV-MANY",
            "allocations": [{"order_id": oid, "amount": "100000"}],
        },
    )
    assert (await summary(oid))["net_collected"] == before
    assert len((await summary(oid))["invoices"]) >= 2
    test_count += 2  # T12/T13

    # T17 và maker-checker.
    await check(
        "PUT",
        f"/customers/{customer}/financial-policy",
        200,
        "manager",
        json={"maker_checker_threshold": "100"},
    )
    adjustment = {
        "charge_type": "DISCOUNT",
        "amount": "-1000",
        "reason": "Giảm phí",
        "idempotency_key": "DISCOUNT-1",
    }
    change = (
        await check(
            "POST",
            f"/purchasing/orders/{oid3}/charges/adjustments",
            201,
            "manager",
            json=adjustment,
        )
    ).json()
    assert change["status"] == "PENDING"
    await check("POST", f"/purchasing/orders/{oid3}/charges/{change['id']}/approve", 403, "manager")
    await check("POST", f"/purchasing/orders/{oid3}/charges/{change['id']}/approve", 200, "admin")
    assert money((await summary(oid3))["total_receivable"]) == Decimal("22399000")
    test_count += 1

    # T16/T19: chưa rõ đơn để tiền chưa phân bổ; thu thừa vẫn thấy số dư.
    await check("POST", f"/finance/transactions/{waiting}/confirm", 200, "manager")
    await receipt("2000000", oid)
    data = await summary(oid)
    assert data["financial_status"] == "OVERPAID" and money(data["credit_balance"]) == Decimal(
        "900000"
    )
    assert data["financially_settled"] is False
    report = (await check("GET", f"/customers/{customer}/receivables", 200, "sale")).json()
    assert money(report["unapplied_credit"]) >= Decimal("500000")
    test_count += 2

    # T20 và phạm vi SALE.
    other_customer = (
        await check(
            "POST",
            "/customers",
            201,
            "other_sale",
            json={"name": "Khách khác", "phone": "0901234567", "address": "HN"},
        )
    ).json()["id"]
    await check("GET", f"/customers/{customer}/receivables", 404, "other_sale")
    await check("GET", f"/purchasing/orders/{oid}/financial-summary", 404, "other_sale")
    other_order = (
        await check(
            "POST",
            "/purchasing/orders",
            201,
            "other_sale",
            json={
                "customer_id": other_customer,
                "items": [{"name": "Khác", "quantity": 1, "unit_price_cny": "1"}],
            },
        )
    ).json()["id"]
    await check(
        "POST",
        f"/finance/transactions/{waiting}/allocations",
        422,
        "manager",
        json={
            "idempotency_key": "CROSS-CUSTOMER",
            "allocations": [{"order_id": other_order, "amount": "1"}],
        },
    )
    await check(
        "POST",
        "/finance/transactions",
        403,
        "sale",
        json={
            "customer_id": customer,
            "amount": "1",
            "method": "CASH",
            "reference_code": "BLOCKED",
            "idempotency_key": "BLOCKED",
            "occurred_at": "2026-11-24T00:00:00Z",
            "reason": "Blocked",
        },
    )
    test_count += 1

    # T18: reconcile lặp, nguồn legacy và phân bổ không bị nhân đôi.
    await check("POST", "/finance/reconciliation", 200, "manager")
    await check("POST", "/finance/reconciliation", 200, "manager")
    data = await summary(oid)
    assert money(data["receipts_allocated"]) == Decimal("23100000")
    test_count += 1
    failed = await receipt("10")
    await check(
        "POST",
        f"/finance/transactions/{failed}/fail",
        200,
        "manager",
        json={"reason": "Ngân hàng từ chối"},
    )
    await check("POST", f"/finance/transactions/{failed}/confirm", 409, "manager")
    reversible = await receipt("10", oid3)
    await check(
        "POST",
        f"/finance/transactions/{reversible}/reverse",
        200,
        "manager",
        json={"reason": "Ghi nhận nhầm"},
    )
    await check(
        "POST",
        f"/finance/transactions/{reversible}/reverse",
        200,
        "manager",
        json={"reason": "Gửi lại"},
    )
    await check(
        "POST",
        f"/finance/transactions/{first}/reverse",
        409,
        "manager",
        json={"reason": "Có hoàn liên quan"},
    )
    history = (
        await check("GET", f"/finance/transactions/{reversible}/history", 200, "sale")
    ).json()["items"]
    assert any(item["action"] == "REVERSE" for item in history)
    await check("GET", f"/purchasing/orders/{oid}/financial-history", 200, "sale")
    await check("GET", "/finance/receivables", 200, "sale")
    await check("GET", "/finance/receivables?financial_status=OVERPAID", 200, "manager")
    await check("GET", "/finance/ui", 200, None)
    print(f"PASS: {test_count} tình huống tài chính, gồm ma trận T01–T20, quyền và maker-checker.")
    if os.environ.get("FINANCE_POSTMAN") == "1":
        from check_cms import PASSWORD
        from support import run_postman

        await run_postman("Logistics-Receivables.postman_collection.json", admin_password=PASSWORD)


if __name__ == "__main__":
    asyncio.run(main(scenarios))
