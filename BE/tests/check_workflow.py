"""Kiểm thử luồng 23 bảng trên MySQL tạm, gồm quyền, tiền và chứng từ."""

import asyncio
import os
import sys
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import httpx
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from support import BackendTransport, statements

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "BE"), str(ROOT / "Gateway")]
PASSWORD = "TestOnly@123456"


async def scenarios(check, users):
    customer = (
        await check(
            "POST",
            "/customers",
            201,
            "sale",
            json={"name": "Khách Demo", "phone": "0901234567", "address": "Hà Nội"},
        )
    ).json()["id"]
    await check("GET", f"/customers/{customer}", 404, "other")
    body = {
        "sku": "AO-001",
        "customer_id": customer,
        "name_vi": "Áo thun",
        "name_en": "T-shirt",
        "hs_code": "61091000",
        "declared_price_usd": "2",
        "country_code": "CN",
        "unit": "Cái",
        "category": "May mặc",
        "declaration_status": "DECLARED",
    }
    await check("POST", "/catalog/products", 422, "sale", json={**body, "hs_code": None})
    await check("POST", "/catalog/products", 422, "sale", json={**body, "country_code": "INVALID"})
    for field in ("label", "brand"):
        await check("POST", "/catalog/products", 422, "sale", json={**body, field: "Demo"})
    created = (await check("POST", "/catalog/products", 201, "sale", json=body)).json()
    assert "brand" not in created["data"] and "label" not in created["data"]
    product = created["id"]
    await check("POST", "/catalog/products", 409, "sale", json=body)
    await check("GET", f"/catalog/products/{product}", 404, "other")
    po = (
        await check(
            "POST",
            "/purchasing/orders",
            201,
            "sale",
            json={
                "customer_id": customer,
                "kind": "ORDER",
                "items": [
                    {
                        "product_id": product,
                        "name": "Áo thun",
                        "quantity": 500,
                        "unit_price_cny": "10",
                    }
                ],
            },
        )
    ).json()["id"]
    endpoint = f"/purchasing/orders/{po}"
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "PURCHASED"})
    await check(
        "PUT",
        endpoint + "/quote",
        200,
        "sale",
        json={"cny_to_vnd": "3500", "purchasing_fee_vnd": "20000", "shipping_fee_vnd": "80000"},
    )
    pricing = {"cny_to_vnd": "3500", "purchasing_fee_vnd": "20000"}
    freight = {"basis": "KG", "quantity": "15", "vat_pct": "8"}
    await check(
        "PUT",
        endpoint + "/quote",
        422,
        "sale",
        json={**pricing, "freight": freight, "shipping_fee_vnd": "1"},
    )
    await check("PUT", endpoint + "/quote", 200, "sale", json={**pricing, "freight": freight})
    recorded = (await check("GET", endpoint, 200, "sale")).json()["data"]["quote"]
    assert Decimal(recorded["shipping_fee_vnd"]) == 81000
    assert Decimal(recorded["freight"]["vat_vnd"]) == 6000
    await check("PATCH", endpoint + "/status", 200, "sale", json={"status": "SUBMITTED"})
    total = (await check("GET", endpoint + "/payment-summary", 200, "sale")).json()
    assert Decimal(total["total_due"]) == 17601000 and Decimal(total["amount_due"]) == 17601000
    receipt = {"amount": "17520000", "method": "BANK_TRANSFER", "reference_code": "THU-HANG"}
    await check("POST", endpoint + "/payments", 403, "sale", json=receipt)
    await check("POST", endpoint + "/payments", 201, "manager", json=receipt)
    await check("POST", endpoint + "/payments", 200, "manager", json=receipt)
    await check("POST", endpoint + "/payments", 409, "manager", json={**receipt, "amount": "100"})
    total = (await check("GET", endpoint + "/payment-summary", 200, "sale")).json()
    assert Decimal(total["amount_due"]) == 81000 and total["payment_status"] == "PARTIAL"
    await check("GET", endpoint + "/payment-summary", 404, "other")
    await check(
        "POST",
        endpoint + "/payments",
        409,
        "manager",
        json={**receipt, "amount": "81001", "reference_code": "OVER"},
    )
    await check("PATCH", endpoint + "/status", 200, "sale", json={"status": "PURCHASED"})
    await check(
        "POST",
        endpoint + "/tracking",
        201,
        "sale",
        json={
            "tracking_code": "SHOP-001",
            "carrier": "Shop",
            "status": "DISPATCHED",
            "occurred_at": "2026-11-01T00:00:00+07:00",
        },
    )
    recipient = {
        "recipient_name": "An",
        "recipient_phone": "0901234567",
        "recipient_address": "Hà Nội",
    }
    recipient["freight"] = {"basis": "CBM", "quantity": "0.08", "vat_pct": "0"}
    ship = (await check("POST", endpoint + "/shipment", 201, "sale", json=recipient)).json()["id"]
    same = (await check("POST", endpoint + "/shipment", 201, "sale", json=recipient)).json()["id"]
    assert same == ship
    await check("PATCH", f"/orders/{ship}/status", 200, "sale", json={"status": "CONFIRMED"})
    item = (await check("GET", f"/orders/{ship}", 200, "sale")).json()["items"][0]["id"]
    pkg = {
        "order_id": ship,
        "weight_kg": "100",
        "length_cm": "100",
        "width_cm": "80",
        "height_cm": "80",
        "items": [{"order_item_id": item, "quantity": 500}],
    }
    await check("POST", "/packages", 403, "sale", json=pkg)
    package = (await check("POST", "/packages", 201, "manager", json=pkg)).json()["id"]
    await check("POST", "/packages", 409, "manager", json=pkg)
    warehouses = (await check("GET", "/warehouses", 200, "manager")).json()["items"]
    assert len(warehouses) == 2 and {w["country_code"] for w in warehouses} == {"CN", "VN"}
    await check("POST", "/warehouses", 405, "manager", json={})
    await check("PUT", "/catalog/entries/UNIT/CAI", 404, json={"name": "Cái"})
    for code in ["CN", "VN"]:
        wid = next(w["id"] for w in warehouses if w["country_code"] == code)
        await check(
            "PATCH",
            f"/packages/{package}/status",
            200,
            "manager",
            json={"status": "IN_WAREHOUSE", "warehouse_id": wid},
        )
        await check(
            "PATCH", f"/packages/{package}/status", 200, "manager", json={"status": "IN_TRANSIT"}
        )
    await check(
        "PATCH", f"/packages/{package}/status", 200, "manager", json={"status": "DELIVERED"}
    )
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "COMPLETED"})
    # API cước của vận chuyển liên kết được ghi vào cùng sổ đơn mua.
    paid = (
        await check(
            "POST",
            "/payments",
            201,
            "manager",
            json={
                "order_id": ship,
                "amount": "80000",
                "method": "CASH",
                "reference_code": "THU-CUOC",
            },
        )
    ).json()
    assert paid["purchase_id"] == po
    await check("GET", f"/payments/{paid['id']}", 404, "other")
    await check("GET", f"/payments?purchase_id={po}", 200, "sale")
    total = (await check("GET", endpoint + "/payment-summary", 200, "sale")).json()
    assert Decimal(total["net_paid"]) == 17600000 and total["payment_status"] == "PAID"
    await check(
        "POST",
        endpoint + "/refunds",
        409,
        "manager",
        json={"amount": "17600001", "method": "CASH", "reference_code": "OVER-REFUND"},
    )
    refund = {"amount": "10000", "method": "CASH", "reference_code": "HOAN-001"}
    await check("POST", endpoint + "/refunds", 201, "manager", json=refund)
    await check("POST", endpoint + "/refunds", 200, "manager", json=refund)
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "COMPLETED"})
    await check(
        "POST", endpoint + "/payments", 201, "manager", json={**refund, "reference_code": "THU-LAI"}
    )
    await check("PATCH", endpoint + "/status", 200, "sale", json={"status": "COMPLETED"})
    # Hợp đồng và hóa đơn chỉ còn các bước cần mô phỏng.
    buyer = (
        await check(
            "POST",
            "/documents/invoice-customers",
            201,
            "sale",
            json={
                "code": "KHHD",
                "customer_id": customer,
                "name": "Công ty Demo",
                "party_type": "COMPANY",
                "tax_code": "0101234567",
                "address": "Hà Nội",
            },
        )
    ).json()["id"]
    contract = (
        await check(
            "POST",
            "/documents/contracts",
            201,
            "sale",
            json={
                "invoice_customer_id": buyer,
                "title": "Hợp đồng",
                "issued_on": "2026-11-01",
                "terms": "Mua hộ và vận chuyển",
                "issuer_name": "Demo",
            },
        )
    ).json()["id"]
    await check("POST", f"/documents/contracts/{contract}/attachments", 404, "sale", json={})
    await check(
        "PATCH",
        f"/documents/contracts/{contract}/status",
        403,
        "sale",
        json={"status": "SIGNED"},
    )
    await check(
        "PATCH",
        f"/documents/contracts/{contract}/status",
        422,
        "manager",
        json={"status": "SIGNED", "attachment_id": 1},
    )
    for status, who, extra in [
        ("SIGNED", "manager", {}),
        ("SENT_TO_CUSTOMER", "sale", {}),
        ("CUSTOMER_RETURNED", "sale", {}),
        ("ARCHIVED", "manager", {}),
    ]:
        await check(
            "PATCH",
            f"/documents/contracts/{contract}/status",
            200,
            who,
            json={"status": status, **extra},
        )
    partner = []
    for kind in ["EXPORTER", "IMPORTER"]:
        partner.append(
            (
                await check(
                    "POST",
                    "/documents/partners",
                    201,
                    json={"code": kind, "name": kind, "partner_type": kind},
                )
            ).json()["id"]
        )
    declaration = (
        await check(
            "POST",
            "/documents/customs-entries",
            201,
            "sale",
            json={
                "declaration_number": "TK-001",
                "customer_id": customer,
                "lot_code": "LO-001",
                "clearance_date": "2026-11-01",
                "exporter_id": partner[0],
                "importer_id": partner[1],
                "usd_to_vnd": "25000",
                "items": [
                    {
                        "product_id": product,
                        "name": "Áo thun",
                        "name_en": "T-shirt",
                        "hs_code": "61091000",
                        "unit": "Cái",
                        "quantity": 500,
                        "unit_value_usd": "2",
                        "import_duty_pct": "10",
                        "vat_pct": "8",
                    }
                ],
            },
        )
    ).json()["id"]
    invoice = (
        await check(
            "POST",
            "/documents/invoices",
            201,
            "sale",
            json={
                "contract_id": contract,
                "customs_entry_ids": [declaration],
                "items": [
                    {
                        "description": "Phí dịch vụ",
                        "quantity": 1,
                        "unit_price_vnd": "100000",
                        "vat_pct": "8",
                    }
                ],
            },
        )
    ).json()
    assert invoice["status"] == "DRAFT"
    iid = invoice["id"]
    assert invoice["data"]["totals"] == {
        "subtotal_vnd": "100000.00",
        "vat_vnd": "8000.00",
        "total_vnd": "108000.00",
    }
    await check("GET", f"/documents/invoices/{iid}", 404, "other")
    await check(
        "PATCH", f"/documents/invoices/{iid}/status", 403, "sale", json={"status": "OFFICIAL"}
    )
    await check(
        "PATCH", f"/documents/invoices/{iid}/status", 422, "manager", json={"status": "OFFICIAL"}
    )
    await check(
        "POST", "/documents/invoices", 422, "sale", json={"contract_id": contract, "items": []}
    )
    await check(
        "POST",
        "/documents/invoices",
        422,
        "sale",
        json={
            "contract_id": contract,
            "items": [
                {"description": "Test", "quantity": 1, "unit_price_vnd": "100000", "vat_pct": "101"}
            ],
        },
    )
    await check("POST", f"/documents/invoices/{iid}/attachments", 404, "manager", json={})
    await check(
        "PATCH",
        f"/documents/invoices/{iid}/status",
        200,
        "manager",
        json={
            "status": "OFFICIAL",
            "official_number": "HD-001",
            "issued_on": "2026-11-01",
        },
    )
    await check(
        "PUT",
        f"/documents/invoices/{iid}",
        409,
        "manager",
        json={
            "items": [
                {
                    "description": "Sửa sau phát hành",
                    "quantity": 1,
                    "unit_price_vnd": "1",
                    "vat_pct": "0",
                }
            ]
        },
    )
    await check(
        "PATCH",
        f"/documents/invoices/{iid}/status",
        200,
        "sale",
        json={"status": "SENT_TO_CUSTOMER"},
    )
    await check(
        "PATCH", f"/documents/invoices/{iid}/status", 200, "manager", json={"status": "COMPLETED"}
    )
    for url in [
        "/reports/orders",
        "/reports/warehouses",
        "/reports/payments?date_from=2026-01-01T00:00:00Z&date_to=2027-01-01T00:00:00Z",
    ]:
        await check("GET", url, 200, "manager")
    await check("GET", "/catalog/products/export", 200, "sale")
    for url in [
        "/finance/transactions",
        "/finance/receivables",
        "/catalog/brand-rights",
        "/documents/lcc-rates",
    ]:
        await check("GET", url, 404)


async def main():
    if not os.getenv("CMS_TEST_DATABASE_URL"):
        raise RuntimeError("Đặt CMS_TEST_DATABASE_URL trỏ tới MySQL thử nghiệm riêng")
    url = make_url(os.environ["CMS_TEST_DATABASE_URL"])
    name = "cms_simple_test_" + uuid4().hex[:20]
    admin = create_async_engine(url)
    db = create_async_engine(url.set(database=name))
    created = False
    try:
        async with admin.begin() as c:
            await c.exec_driver_sql(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            created = True
        os.environ.update(
            DATABASE_URL=url.set(database=name).render_as_string(hide_password=False),
            JWT_SECRET_KEY="simple-test-jwt-" * 4,
            GATEWAY_SHARED_SECRET="simple-test-gateway-" * 4,
        )
        async with db.begin() as c:
            await c.exec_driver_sql("SET sql_notes=0")
            for part in [
                "schema",
                "procedures",
                "customers",
                "orders",
                "fulfillment",
                "payments",
                "reports",
                "erp",
                "ho_so_procedures",
            ]:
                for statement in statements(ROOT / "sql" / f"cms_logistics_{part}.sql"):
                    await c.execute(text(statement))
            assert (
                len(
                    (
                        await c.exec_driver_sql("SHOW FULL TABLES WHERE Table_type='BASE TABLE'")
                    ).all()
                )
                == 23
            )
        from application.main import app
        from application.tao_quan_tri import AdminInput, create_initial_admin
        from gateway_app.cau_hinh import Settings
        from gateway_app.dieu_phoi import create_app

        await create_initial_admin(
            db, AdminInput(username="admin", full_name="Admin", password=PASSWORD)
        )
        gateway = create_app(Settings(_env_file=None), BackendTransport(app))
        tokens = {}
        count = 0
        users = {}
        async with (
            app.router.lifespan_context(app),
            gateway.router.lifespan_context(gateway),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=gateway), base_url="http://test"
            ) as client,
        ):

            async def check(method, path, status, who="admin", **kw):
                nonlocal count
                response = await client.request(method, path, headers=tokens.get(who, {}), **kw)
                count += 1
                assert response.status_code == status, (
                    method,
                    path,
                    who,
                    response.status_code,
                    response.text[:1500],
                )
                return response

            for username, role in [
                ("admin", "ADMIN"),
                ("sale", "SALE"),
                ("other", "SALE"),
                ("manager", "MANAGER"),
            ]:
                if username != "admin":
                    users[username] = (
                        await check(
                            "POST",
                            "/auth/register",
                            201,
                            json={
                                "username": username,
                                "password": PASSWORD,
                                "full_name": username,
                                "role": role,
                            },
                        )
                    ).json()["id"]
                logged = (
                    await check(
                        "POST",
                        "/auth/login",
                        200,
                        None,
                        json={"username": username, "password": PASSWORD},
                    )
                ).json()
                users[username] = logged["user"]["id"]
                tokens[username] = {"Authorization": "Bearer " + logged["access_token"]}
            await check("GET", "/customers", 401, None)
            await scenarios(check, users)
            print(
                f"PASS: {count} kiểm tra HTTP, 23 bảng, toàn bộ tiền đơn mua và quy trình chứng từ ngắn gọn."
            )
    finally:
        await db.dispose()
        if created:
            async with admin.begin() as c:
                await c.exec_driver_sql(f"DROP DATABASE `{name}`")
        await admin.dispose()


if __name__ == "__main__":
    asyncio.run(main())
