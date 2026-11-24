"""Kiểm thử ba phân hệ CMS qua Gateway và một database MySQL dùng một lần."""

import asyncio
import base64
import os
import sys
import uuid
from collections.abc import Awaitable, Callable
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import httpx
from dotenv import dotenv_values
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from support import BackendTransport, statements

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "BE"), str(ROOT / "Gateway")]
PASSWORD = "CheckOnly@123456"
Check = Callable[..., Awaitable[httpx.Response]]


def validate_xlsx(response, contains):
    assert response.headers["content-type"].endswith("spreadsheetml.sheet")
    with ZipFile(BytesIO(response.content)) as archive:
        assert archive.testzip() is None
        assert contains.encode() in archive.read("xl/worksheets/sheet1.xml")


async def make_customer(check, users):
    return (
        await check(
            "POST",
            "/customers",
            201,
            "sale",
            json={
                "name": "Khách CMS",
                "phone": "0901234567",
                "address": "Hà Nội",
            },
        )
    ).json()["id"]


async def catalog_flow(check, customer):
    for kind, code, name in [
        ("COUNTRY", "CN", "Trung Quốc"),
        ("UNIT", "PCS", "Cái"),
        ("CATEGORY", "GEAR", "Phụ kiện"),
        ("PACKAGE_TYPE", "BOX", "Hộp"),
    ]:
        await check("PUT", f"/catalog/entries/{kind}/{code}", 200, json={"name": name})
    entries = (await check("GET", "/catalog/entries/UNIT", 200)).json()["items"]
    assert entries[0]["data"]["entry_code"] == "PCS"
    brand = (
        await check(
            "POST",
            "/catalog/brand-rights",
            201,
            "sale",
            json={
                "code": "BR-01",
                "customer_id": customer,
                "brand": "Demo Brand",
                "grantor": "Nhà sản xuất",
                "grantee": "Nhà phân phối",
                "authorization_number": "AUTH-01",
                "valid_from": "2020-01-01",
                "valid_to": "2099-12-31",
            },
        )
    ).json()["id"]
    document = {
        "file_name": "uy-quyen.pdf",
        "media_type": "application/pdf",
        "content_base64": base64.b64encode(b"%PDF-file-test").decode(),
    }
    attachment = (
        await check(
            "POST", f"/catalog/brand-rights/{brand}/attachments", 201, "sale", json=document
        )
    ).json()["id"]
    assert (
        await check("GET", f"/catalog/brand-rights/{brand}/attachments/{attachment}", 200, "sale")
    ).content == b"%PDF-file-test"
    await check("GET", f"/catalog/brand-rights/{brand}", 404, "other_sale")
    await check("GET", "/catalog/brand-rights?valid_on=2019-01-01", 200)
    payload = {
        "sku": "SKU-001",
        "customer_id": customer,
        "name_vi": "Sản phẩm thử",
        "name_en": "Demo",
        "hs_code": "123456",
        "declared_price_usd": "10.50",
        "unit_code": "PCS",
        "country_code": "CN",
        "category_code": "GEAR",
        "package_type_code": "BOX",
        "declaration_status": "DECLARED",
        "brand_right_id": brand,
        "brand": "Demo Brand",
        "lot_code": "LOT-001",
    }
    await check("POST", "/catalog/products", 422, "sale", json={**payload, "unit_code": "UNKNOWN"})
    sku = (await check("POST", "/catalog/products", 201, "sale", json=payload)).json()["id"]
    await check("PUT", f"/catalog/products/{sku}/favorite", 404, "sale", json={})
    await check("GET", f"/catalog/products/{sku}", 404, "other_sale")
    validate_xlsx(await check("GET", "/catalog/products/export", 200, "sale"), "SKU-001")
    return sku


async def purchasing_flow(check, customer, sku):
    order_body = {
        "customer_id": customer,
        "kind": "QUOTE",
        "items": [{"product_id": sku, "name": "Hàng", "quantity": 2, "unit_price_cny": "10.00"}],
    }
    order = (await check("POST", "/purchasing/orders", 201, "sale", json=order_body)).json()
    oid = order["id"]
    endpoint = f"/purchasing/orders/{oid}"
    await check("GET", endpoint, 404, "other_sale")
    await check("GET", endpoint, 200, "sale")
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "SUBMITTED"})
    rate = {
        "cny_to_vnd": "3500",
        "purchasing_fee_vnd": "100",
        "shipping_fee_vnd": "200",
    }
    quote = (await check("PUT", endpoint + "/quote", 200, "sale", json=rate)).json()
    assert quote["data"]["quote"]["total_vnd"] == "70300.00"
    await check(
        "POST", "/purchasing/orders", 409, "sale", json={**order_body, "source_quote_id": oid}
    )
    requested = (
        await check("PATCH", endpoint + "/status", 200, "sale", json={"status": "SUBMITTED"})
    ).json()
    assert requested["id"] == oid and requested["data"]["kind"] == "ORDER"
    await check("PATCH", endpoint + "/status", 200, "manager", json={"status": "PURCHASED"})
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "COMPLETED"})
    await check(
        "POST",
        endpoint + "/tracking",
        201,
        "sale",
        json={
            "tracking_code": "CNSHOP-001",
            "carrier": "Shop demo",
            "status": "DISPATCHED",
            "occurred_at": "2026-11-01T00:00:00+07:00",
        },
    )
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "COMPLETED"})
    shipment = (
        await check(
            "POST",
            endpoint + "/shipment",
            201,
            "sale",
            json={
                "recipient_name": "Minh",
                "recipient_phone": "0901234567",
                "recipient_address": "Hà Nội",
            },
        )
    ).json()
    retried = (
        await check(
            "POST",
            endpoint + "/shipment",
            201,
            "sale",
            json={
                "recipient_name": "Minh",
                "recipient_phone": "0901234567",
                "recipient_address": "Hà Nội",
            },
        )
    ).json()
    assert retried["id"] == shipment["id"]
    await check(
        "POST",
        endpoint + "/shipment",
        404,
        "other_sale",
        json={
            "recipient_name": "Minh",
            "recipient_phone": "0901234567",
            "recipient_address": "Hà Nội",
        },
    )
    tracking = (await check("GET", endpoint + "/tracking", 200, "sale")).json()
    assert tracking["shipment"]["id"] == shipment["id"]
    assert tracking["supplier_tracking"][0]["data"]["occurred_at"] == "2026-10-31T17:00:00+00:00"
    await check(
        "PATCH", f"/orders/{shipment['id']}/status", 200, "sale", json={"status": "CONFIRMED"}
    )
    item = (await check("GET", f"/orders/{shipment['id']}", 200)).json()["items"][0]["id"]
    package = (
        await check(
            "POST",
            "/packages",
            201,
            "manager",
            json={
                "order_id": shipment["id"],
                "weight_kg": "2",
                "length_cm": "20",
                "width_cm": "20",
                "height_cm": "20",
                "items": [{"order_item_id": item, "quantity": 2}],
            },
        )
    ).json()["id"]
    for country in ("CN", "VN"):
        warehouse = (
            await check(
                "POST",
                "/warehouses",
                201,
                json={
                    "warehouse_code": "WH-" + country,
                    "name": "Kho " + country,
                    "address": "Địa chỉ",
                    "country_code": country,
                },
            )
        ).json()["id"]
        await check(
            "PATCH",
            f"/packages/{package}/status",
            200,
            "manager",
            json={"status": "IN_WAREHOUSE", "warehouse_id": warehouse},
        )
        await check(
            "PATCH", f"/packages/{package}/status", 200, "manager", json={"status": "IN_TRANSIT"}
        )
    await check(
        "PATCH", f"/packages/{package}/status", 200, "manager", json={"status": "DELIVERED"}
    )
    await check("PATCH", endpoint + "/status", 409, "sale", json={"status": "COMPLETED"})
    payment = (
        await check(
            "POST",
            "/finance/transactions",
            201,
            "manager",
            json={
                "customer_id": customer,
                "amount": "70300",
                "method": "CASH",
                "reference_code": "CMS-RECEIPT",
                "idempotency_key": "CMS-RECEIPT",
                "occurred_at": "2026-11-24T00:00:00Z",
                "reason": "Thanh toán toàn đơn",
            },
        )
    ).json()["id"]
    await check(
        "POST",
        f"/finance/transactions/{payment}/confirm",
        200,
        "manager",
        json={
            "idempotency_key": "CMS-ALLOC",
            "allocations": [{"order_id": oid, "amount": "70300"}],
        },
    )
    return (
        await check("PATCH", endpoint + "/status", 200, "sale", json={"status": "COMPLETED"})
    ).json()["id"]


async def documents_flow(check, customer, sku, users):
    invoice_customer = (
        await check(
            "POST",
            "/documents/invoice-customers",
            201,
            "sale",
            json={
                "code": "INV-CUSTOMER",
                "customer_id": customer,
                "name": "Công ty Demo",
                "party_type": "COMPANY",
                "tax_code": "0123456789",
                "address": "Hà Nội",
            },
        )
    ).json()["id"]
    await check("GET", f"/documents/invoice-customers/{invoice_customer}", 404, "other_sale")
    ids = []
    for kind in ("EXPORTER", "IMPORTER"):
        ids.append(
            (
                await check(
                    "POST",
                    "/documents/partners",
                    201,
                    json={
                        "code": kind,
                        "name": kind + " Demo",
                        "partner_type": kind,
                    },
                )
            ).json()["id"]
        )
    await check(
        "PUT",
        "/documents/lcc-rates/TRUCK_13M",
        200,
        "manager",
        json={
            "amount_vnd": "100",
            "effective_date": "2020-01-01",
        },
    )
    await check(
        "PUT",
        "/documents/lcc-rates/TRUCK_13M",
        200,
        "manager",
        json={
            "amount_vnd": "999",
            "effective_date": "2099-01-01",
        },
    )
    base = {
        "name": "Phụ kiện",
        "quantity": 2,
        "unit_value_usd": "10.50",
        "import_duty_pct": "5",
        "vat_pct": "10",
    }
    price = (
        await check(
            "POST",
            "/documents/declaration-estimates",
            200,
            "sale",
            json={
                "usd_to_vnd": "25000",
                "freight_usd": "2",
                "vehicle": "TRUCK_13M",
                "items": [base],
            },
        )
    ).json()
    assert price["totals"]["customs_value_vnd"] == "575000.00"
    assert price["totals"]["tax_plus_lcc_vnd"] == "89225.00"
    declaration = (
        await check(
            "POST",
            "/documents/customs-entries",
            201,
            "sale",
            json={
                "declaration_number": "HQ-001",
                "customer_id": customer,
                "lot_code": "LOT-001",
                "clearance_date": "2026-11-01",
                "exporter_id": ids[0],
                "importer_id": ids[1],
                "usd_to_vnd": "25000",
                "items": [
                    {
                        **base,
                        "product_id": sku,
                        "hs_code": "123456",
                        "name_en": "Demo",
                        "unit_code": "PCS",
                    }
                ],
            },
        )
    ).json()["id"]
    rows = (
        await check("GET", "/documents/customs-entries?hs_code=123456&lot_code=LOT-001", 200)
    ).json()["items"]
    assert [row["id"] for row in rows] == [declaration]
    validate_xlsx(
        await check("GET", "/documents/customs-entries/export?hs_code=123456", 200), "HQ-001"
    )
    body = {
        "invoice_customer_id": invoice_customer,
        "title": "<Hợp đồng>",
        "issued_on": "2026-11-01",
        "terms": "Điều khoản thử",
        "issuer_name": "Đơn vị Logistics",
    }
    contracts = await asyncio.gather(
        *(check("POST", "/documents/contracts", 201, "sale", json=body) for _ in range(2))
    )
    assert {x.json()["code"] for x in contracts} == {"HD-2026-000001", "HD-2026-000002"}
    contract = contracts[0].json()["id"]
    prefix = f"/documents/contracts/{contract}"
    rendered = (await check("GET", prefix + "/print", 200, "sale")).text
    assert "&lt;Hợp đồng&gt;" in rendered and "<Hợp đồng>" not in rendered
    await check("PATCH", prefix + "/status", 403, "sale", json={"status": "SALES_APPROVED"})
    await check(
        "PUT",
        "/documents/approvers",
        200,
        json={"user_id": users["sale"], "permission": "SALES_DEPUTY", "enabled": True},
    )
    await check("PATCH", prefix + "/status", 200, "manager", json={"status": "SALES_APPROVED"})
    await check("PATCH", prefix + "/status", 422, json={"status": "DIRECTOR_SIGNED"})
    pdf = {
        "file_name": "ban-ky.pdf",
        "media_type": "application/pdf",
        "content_base64": base64.b64encode(b"%PDF-test-document").decode(),
    }
    signed_file = (await check("POST", prefix + "/attachments", 201, "sale", json=pdf)).json()["id"]
    await check(
        "PATCH",
        prefix + "/status",
        200,
        json={
            "status": "DIRECTOR_SIGNED",
            "attachment_id": signed_file,
        },
    )
    await check("PATCH", prefix + "/status", 200, "sale", json={"status": "SENT_TO_CUSTOMER"})
    await check(
        "PATCH",
        prefix + "/status",
        200,
        "sale",
        json={"status": "CUSTOMER_RETURNED", "attachment_id": signed_file},
    )
    await check("PATCH", prefix + "/status", 403, "sale", json={"status": "ARCHIVED"})
    await check("PATCH", prefix + "/status", 200, "manager", json={"status": "ARCHIVED"})

    body = {
        "contract_id": contract,
        "customs_entry_ids": [declaration],
        "items": [{"description": "Phí", "quantity": 2, "unit_price_vnd": "1000", "vat_pct": "10"}],
    }
    invoice = (await check("POST", "/documents/invoices", 201, "sale", json=body)).json()
    assert invoice["data"]["totals"]["total_vnd"] == "2200.00"
    prefix = f"/documents/invoices/{invoice['id']}"
    for role, state in [
        ("manager", "SALES_REVIEW"),
        ("admin", "SALES_APPROVED"),
        ("admin", "DIRECTOR_APPROVED"),
    ]:
        await check("PATCH", prefix + "/status", 200, role, json={"status": state})
    official = {"status": "OFFICIAL", "official_number": "INV-2026-0001", "issued_on": "2026-11-01"}
    await check("PATCH", prefix + "/status", 422, "manager", json=official)
    file_id = (await check("POST", prefix + "/attachments", 201, "manager", json=pdf)).json()["id"]
    await check(
        "PATCH", prefix + "/status", 200, "manager", json={**official, "attachment_id": file_id}
    )
    for state in ("SENT_TO_CUSTOMER", "COMPLETED"):
        await check("PATCH", prefix + "/status", 200, "manager", json={"status": state})
    assert len((await check("GET", prefix + "/history", 200)).json()["items"]) >= 7
    validate_xlsx(await check("GET", "/documents/invoices/export", 200), "INV-2026-0001")


async def main(extra_flow=None):
    setting = (
        os.environ.get("CMS_TEST_DATABASE_URL") or dotenv_values(ROOT / "BE/.env")["DATABASE_URL"]
    )
    url = make_url(setting)
    name = "cms_extension_test_" + uuid.uuid4().hex[:20]
    admin = create_async_engine(url)
    db = create_async_engine(url.set(database=name))
    created = False
    try:
        async with admin.begin() as conn:
            await conn.exec_driver_sql(
                f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            created = True
        os.environ.update(
            DEBUG="false",
            DATABASE_URL=url.set(database=name).render_as_string(hide_password=False),
            JWT_SECRET_KEY="cms-extensions-test-jwt-" * 4,
            GATEWAY_SHARED_SECRET="cms-extensions-test-gateway-" * 4,
        )
        from application.infrastructure.security.mat_khau import Argon2PasswordHasher
        from application.khoi_dong import app as backend
        from gateway_app.cau_hinh import Settings
        from gateway_app.dieu_phoi import create_app

        async with db.begin() as conn:
            await conn.exec_driver_sql("SET sql_notes=0")
            for file in (
                "schema",
                "procedures",
                "customers",
                "orders",
                "fulfillment",
                "payments",
                "reports",
                "erp",
                "erp",
                "receivables",
                "receivables",
            ):
                for statement in statements(ROOT / "sql" / f"cms_logistics_{file}.sql"):
                    await conn.exec_driver_sql(statement)
            tables = set((await conn.exec_driver_sql("SHOW TABLES")).scalars())
            assert tables == {
                "nguoi_dung",
                "ma_lam_moi",
                "khach_hang",
                "don_hang",
                "chi_tiet_don_hang",
                "kho_hang",
                "kien_hang",
                "chi_tiet_kien_hang",
                "lich_su_van_chuyen",
                "thanh_toan",
                "ho_so",
                "lich_su_ho_so",
                "tep_dinh_kem",
                "bo_dem_chung_tu",
                "quyen_duyet_chung_tu",
                "lien_ket_van_chuyen",
                "khoan_phai_thu",
                "giao_dich_tien",
                "phan_bo_thanh_toan",
                "duyet_cong_no",
                "phan_bo_hoa_don",
                "chinh_sach_cong_no",
                "ngoai_le_doi_soat",
            }
            digest = await Argon2PasswordHasher().hash(PASSWORD)
            users = {}
            for user, role in [
                ("admin", "ADMIN"),
                ("sale", "SALE"),
                ("other_sale", "SALE"),
                ("manager", "MANAGER"),
            ]:
                users[user] = (
                    await conn.execute(
                        text(
                            "INSERT INTO nguoi_dung(ten_dang_nhap,ho_ten,mat_khau_bam,vai_tro)"
                            " VALUES(:user,:user,:digest,:role)"
                        ),
                        {"user": user, "digest": digest, "role": role},
                    )
                ).lastrowid

        gateway = create_app(Settings(_env_file=None), BackendTransport(backend))
        async with (
            backend.router.lifespan_context(backend),
            gateway.router.lifespan_context(gateway),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=gateway), base_url="http://gateway"
            ) as client,
        ):
            tokens = {}
            count = 0

            async def check(method, path, status, who="admin", **kwargs):
                nonlocal count
                headers = tokens.get(who, {})
                response = await client.request(method, path, headers=headers, **kwargs)
                assert response.status_code in (
                    status if isinstance(status, tuple) else (status,)
                ), (
                    method,
                    path,
                    who,
                    response.status_code,
                    response.text[:500],
                )
                count += 1
                return response

            for username in users:
                token = (
                    await check(
                        "POST",
                        "/auth/login",
                        200,
                        None,
                        json={"username": username, "password": PASSWORD},
                    )
                ).json()["access_token"]
                tokens[username] = {"Authorization": f"Bearer {token}"}
            await check(
                "POST",
                "/auth/register",
                401,
                None,
                json={"username": "public01", "password": PASSWORD, "full_name": "Public"},
            )
            await check(
                "POST",
                "/auth/register",
                403,
                "sale",
                json={"username": "blocked01", "password": PASSWORD, "full_name": "Blocked"},
            )
            created_staff = (
                await check(
                    "POST",
                    "/auth/register",
                    201,
                    "manager",
                    json={
                        "username": "newstaff",
                        "password": PASSWORD,
                        "full_name": "Nhân viên",
                        "role": "SALE",
                    },
                )
            ).json()
            assert created_staff["role"] == "SALE"
            await check(
                "POST",
                "/customers",
                422,
                "sale",
                json={"name": "Khách", "phone": "0901234567", "address": "HN", "user_id": 1},
            )
            await check("GET", "/users", 403, "sale")
            await check("GET", "/users", 200, "manager")
            await check("GET", "/catalog/products", 401, None)
            await check("GET", "/orders", 200)
            customer = await make_customer(check, users)
            sku = await catalog_flow(check, customer)
            await purchasing_flow(check, customer, sku)
            await documents_flow(check, customer, sku, users)
            if extra_flow:
                await extra_flow(check, customer, sku, users, db)
            print(f"PASS: {count} kiểm tra HTTP CMS qua Gateway → Backend → MySQL.")
    finally:
        await db.dispose()
        if created:
            async with admin.begin() as conn:
                await conn.exec_driver_sql(f"DROP DATABASE `{name}`")
        await admin.dispose()


if __name__ == "__main__":
    asyncio.run(main())
