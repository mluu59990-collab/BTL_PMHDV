"""REST API phân hệ Chứng từ."""

from datetime import date
from html import escape

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from application.application.services.ho_so import load
from application.application.use_cases.documents import chung_tu as use_case
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import Code
from application.domain.models.documents.chung_tu import (
    AssignApprover,
    ContractCreate,
    ContractDetails,
    ContractStatus,
    ContractTransition,
    CustomsCreate,
    CustomsEntry,
    DeclarationEstimate,
    InvoiceCreate,
    InvoiceCustomer,
    InvoiceCustomerCreate,
    InvoiceDetails,
    InvoiceStatus,
    InvoiceTransition,
    LccFee,
    PartnerKind,
    TradePartner,
    TradePartnerCreate,
    Vehicle,
)
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.http.duong_dan_ho_so import record_routes
from application.infrastructure.http.phu_thuoc_ho_so import (
    Admin,
    Documents,
    Finance,
    Limit,
    Offset,
    Search,
    Store,
)
from application.infrastructure.http.xac_thuc import require_roles
from application.infrastructure.http.xuat_du_lieu import EXPORT_LIMIT, record_columns, spreadsheet

router = APIRouter(prefix="/documents", tags=["Chứng từ"])
docs_access = require_roles("ADMIN", "MANAGER", "SALE")
finance_access = require_roles("ADMIN", "MANAGER")


@router.get("/partners")
async def list_partners(
    store: Store,
    actor: Documents,
    search: Search = None,
    kind: PartnerKind | None = None,
    sale_id: PositiveID | None = None,
    active_only: bool = True,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.PARTNER,
            search=search,
            actor=actor,
            fields={"partner_type": kind, "sale_id": sale_id},
            status="ACTIVE" if active_only else None,
            limit=limit,
            offset=offset,
        )
    }


@router.post("/partners", status_code=201)
async def create_partner(body: TradePartnerCreate, store: Store, actor: Documents):
    return await use_case.create_master(store, Registry.PARTNER, actor, body)


@router.get("/partners/{record_id}")
async def get_partner(record_id: PositiveID, store: Store, actor: Documents):
    return await load(store, Registry.PARTNER, record_id, actor)


@router.put("/partners/{record_id}")
async def update_partner(record_id: PositiveID, body: TradePartner, store: Store, actor: Documents):
    return await use_case.update_master(store, Registry.PARTNER, actor, record_id, body)


@router.delete("/partners/{record_id}")
async def deactivate_partner(record_id: PositiveID, store: Store, actor: Documents):
    return await use_case.deactivate_master(store, Registry.PARTNER, actor, record_id)


@router.get("/invoice-customers")
async def list_invoice_customers(
    store: Store,
    actor: Documents,
    search: Search = None,
    customer_id: PositiveID | None = None,
    active_only: bool = True,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.INVOICE_CUSTOMER,
            search=search,
            customer=customer_id,
            actor=actor,
            status="ACTIVE" if active_only else None,
            limit=limit,
            offset=offset,
        )
    }


@router.post("/invoice-customers", status_code=201)
async def create_invoice_customer(body: InvoiceCustomerCreate, store: Store, actor: Documents):
    return await use_case.create_master(store, Registry.INVOICE_CUSTOMER, actor, body)


@router.get("/invoice-customers/{record_id}")
async def get_invoice_customer(record_id: PositiveID, store: Store, actor: Documents):
    return await load(store, Registry.INVOICE_CUSTOMER, record_id, actor)


@router.put("/invoice-customers/{record_id}")
async def update_invoice_customer(
    record_id: PositiveID, body: InvoiceCustomer, store: Store, actor: Documents
):
    return await use_case.update_master(store, Registry.INVOICE_CUSTOMER, actor, record_id, body)


@router.delete("/invoice-customers/{record_id}")
async def deactivate_invoice_customer(record_id: PositiveID, store: Store, actor: Finance):
    return await use_case.deactivate_master(store, Registry.INVOICE_CUSTOMER, actor, record_id)


@router.get("/lcc-rates")
async def list_lcc(
    store: Store,
    actor: Documents,
    vehicle: Vehicle | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.LCC, fields={"vehicle": vehicle}, limit=limit, offset=offset
        )
    }


@router.put("/lcc-rates/{vehicle}")
async def update_lcc(vehicle: Vehicle, body: LccFee, store: Store, actor: Finance):
    return await use_case.set_lcc(store, vehicle, actor, body)


@router.post("/declaration-estimates")
async def estimate_declaration(body: DeclarationEstimate, store: Store, actor: Documents):
    return await use_case.evaluate(store, body)


async def customs_rows(
    store,
    actor,
    search,
    customer_id,
    lot_code,
    exporter_id,
    importer_id,
    hs_code,
    cleared_from,
    cleared_to,
    limit,
    offset,
):
    return await store.list(
        Registry.CUSTOMS,
        actor=actor,
        search=search,
        customer=customer_id,
        fields={"lot_code": lot_code, "exporter_id": exporter_id, "importer_id": importer_id},
        item_hs_code=hs_code,
        ranges=(("clearance_date", cleared_from, cleared_to),),
        limit=limit,
        offset=offset,
    )


@router.get("/customs-entries")
async def list_customs(
    store: Store,
    actor: Documents,
    search: Search = None,
    customer_id: PositiveID | None = None,
    lot_code: Code | None = None,
    exporter_id: PositiveID | None = None,
    importer_id: PositiveID | None = None,
    hs_code: Search = None,
    cleared_from: date | None = None,
    cleared_to: date | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await customs_rows(
            store,
            actor,
            search,
            customer_id,
            lot_code,
            exporter_id,
            importer_id,
            hs_code,
            cleared_from,
            cleared_to,
            limit,
            offset,
        )
    }


@router.get("/customs-entries/export")
async def export_customs(
    store: Store,
    actor: Documents,
    search: Search = None,
    customer_id: PositiveID | None = None,
    lot_code: Code | None = None,
    exporter_id: PositiveID | None = None,
    importer_id: PositiveID | None = None,
    hs_code: Search = None,
    cleared_from: date | None = None,
    cleared_to: date | None = None,
):
    rows = await customs_rows(
        store,
        actor,
        search,
        customer_id,
        lot_code,
        exporter_id,
        importer_id,
        hs_code,
        cleared_from,
        cleared_to,
        EXPORT_LIMIT + 1,
        0,
    )
    from application.domain.ngoai_le import UseCaseError

    if len(rows) > EXPORT_LIMIT:
        raise UseCaseError(422, "Kết quả xuất vượt 5000 hồ sơ. Hãy lọc lại dữ liệu.")
    lines = []
    for row in rows:
        details = row["data"]
        for line, price in zip(details["items"], details["valuation"]["items"], strict=True):
            if hs_code is None or line["hs_code"] == hs_code:
                lines.append({**row, "data": details | line | price})
            if len(lines) > EXPORT_LIMIT:
                raise UseCaseError(422, "Kết quả xuất vượt 5000 dòng hàng. Hãy lọc lại dữ liệu.")
    return spreadsheet(
        lines,
        record_columns(
            [
                ("Lô hàng", "lot_code"),
                ("Ngày thông quan", "clearance_date"),
                ("Mã HS", "hs_code"),
                ("Tên hàng", "name"),
                ("Tên tiếng Anh", "name_en"),
                ("Model", "model"),
                ("SL", "quantity"),
                ("ĐVT", "unit_code"),
                ("Đơn giá USD", "unit_value_usd"),
                ("Tỷ giá", "usd_to_vnd"),
                ("Trị giá khai VND", "customs_value_vnd"),
                ("VAT", "vat_vnd"),
                ("Thuế NK", "import_duty_vnd"),
                ("ID đơn vị XK", "exporter_id"),
                ("ID đơn vị NK", "importer_id"),
            ]
        ),
        "lich-su-khai-hang.xlsx",
    )


@router.post("/customs-entries", status_code=201)
async def create_customs(body: CustomsCreate, store: Store, actor: Documents):
    return await use_case.create_customs(store, actor, body)


@router.get("/customs-entries/{record_id}")
async def get_customs(record_id: PositiveID, store: Store, actor: Documents):
    return await load(store, Registry.CUSTOMS, record_id, actor)


@router.put("/customs-entries/{record_id}")
async def amend_customs(record_id: PositiveID, body: CustomsEntry, store: Store, actor: Finance):
    return await use_case.amend_customs(store, actor, record_id, body)


@router.put("/approvers")
async def set_approver(body: AssignApprover, store: Store, actor: Admin):
    await store.set_approver(body.user_id, body.permission, body.enabled)
    await store.commit()
    return body


@router.get("/contracts")
async def list_contracts(
    store: Store,
    actor: Documents,
    search: Search = None,
    status: ContractStatus | None = None,
    customer_id: PositiveID | None = None,
    invoice_customer_id: PositiveID | None = None,
    issued_from: date | None = None,
    issued_to: date | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.CONTRACT,
            actor=actor,
            search=search,
            status=status,
            customer=customer_id,
            parent=invoice_customer_id,
            ranges=(("issued_on", issued_from, issued_to),),
            limit=limit,
            offset=offset,
        )
    }


@router.get("/contracts/export")
async def export_contracts(
    store: Store,
    actor: Documents,
    search: Search = None,
    status: ContractStatus | None = None,
    customer_id: PositiveID | None = None,
    issued_from: date | None = None,
    issued_to: date | None = None,
):
    rows = await store.list(
        Registry.CONTRACT,
        actor=actor,
        search=search,
        status=status,
        customer=customer_id,
        ranges=(("issued_on", issued_from, issued_to),),
        limit=EXPORT_LIMIT + 1,
    )
    return spreadsheet(
        rows,
        record_columns(
            [
                ("Tên hợp đồng", "title"),
                ("Ngày lập", "issued_on"),
                ("Hạn hiệu lực", "valid_until"),
                ("Bên phát hành", "issuer_name"),
                ("Ghi chú", "last_status_note"),
            ]
        ),
        "hop-dong.xlsx",
    )


@router.post("/contracts", status_code=201)
async def create_contract(body: ContractCreate, store: Store, actor: Documents):
    return await use_case.create_contract(store, actor, body)


@router.get("/contracts/{record_id}")
async def get_contract(record_id: PositiveID, store: Store, actor: Documents):
    return await load(store, Registry.CONTRACT, record_id, actor)


@router.put("/contracts/{record_id}")
async def update_contract(
    record_id: PositiveID, body: ContractDetails, store: Store, actor: Documents
):
    return await use_case.update_contract(store, actor, record_id, body)


@router.patch("/contracts/{record_id}/status")
async def transition_contract(
    record_id: PositiveID, body: ContractTransition, store: Store, actor: Documents
):
    return await use_case.transition_contract(store, actor, record_id, body)


@router.get("/contracts/{record_id}/print", response_class=HTMLResponse)
async def print_contract(record_id: PositiveID, store: Store, actor: Documents):
    row = await load(store, Registry.CONTRACT, record_id, actor)
    data = row["data"]
    fields = [
        ("Số hợp đồng", row["code"]),
        ("Trạng thái", row["status"]),
        ("Ngày lập", data["issued_on"]),
        ("Đến ngày", data.get("valid_until")),
        ("Bên phát hành", data["issuer_name"]),
        ("MST bên phát hành", data.get("issuer_tax_code")),
        ("Địa chỉ phát hành", data.get("issuer_address")),
        ("Khách hàng", data["invoice_customer"]["name"]),
        ("MST khách hàng", data["invoice_customer"]["tax_code"]),
        ("Địa chỉ khách", data["invoice_customer"]["address"]),
        ("Điều khoản", data["terms"]),
    ]
    content = "".join(
        f"<dt>{label}</dt><dd>{escape(str(value or '—'))}</dd>" for label, value in fields
    )
    return HTMLResponse(
        f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Hợp đồng</title><body>'
        f"<h1>{escape(data['title'])}</h1><dl>{content}</dl></body></html>",
        headers={"Content-Security-Policy": "default-src 'none'", "Cache-Control": "no-store"},
    )


@router.get("/invoices")
async def list_invoices(
    store: Store,
    actor: Documents,
    search: Search = None,
    status: InvoiceStatus | None = None,
    customer_id: PositiveID | None = None,
    contract_id: PositiveID | None = None,
    issued_from: date | None = None,
    issued_to: date | None = None,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return {
        "items": await store.list(
            Registry.INVOICE,
            actor=actor,
            search=search,
            status=status,
            customer=customer_id,
            parent=contract_id,
            ranges=(("issued_on", issued_from, issued_to),),
            limit=limit,
            offset=offset,
        )
    }


@router.get("/invoices/export")
async def export_invoices(
    store: Store,
    actor: Documents,
    search: Search = None,
    status: InvoiceStatus | None = None,
    customer_id: PositiveID | None = None,
    contract_id: PositiveID | None = None,
    issued_from: date | None = None,
    issued_to: date | None = None,
):
    rows = await store.list(
        Registry.INVOICE,
        actor=actor,
        search=search,
        status=status,
        customer=customer_id,
        parent=contract_id,
        ranges=(("issued_on", issued_from, issued_to),),
        limit=EXPORT_LIMIT + 1,
    )
    return spreadsheet(
        [{**row, "data": row["data"] | row["data"]["totals"]} for row in rows],
        record_columns(
            [
                ("Số hóa đơn", "official_number"),
                ("Ngày xuất", "issued_on"),
                ("Tiền trước thuế", "subtotal_vnd"),
                ("VAT", "vat_vnd"),
                ("Tổng tiền", "total_vnd"),
            ]
        ),
        "hoa-don.xlsx",
    )


@router.post("/invoices", status_code=201)
async def create_invoice(body: InvoiceCreate, store: Store, actor: Documents):
    return await use_case.create_invoice(store, actor, body)


@router.get("/invoices/{record_id}")
async def get_invoice(record_id: PositiveID, store: Store, actor: Documents):
    return await load(store, Registry.INVOICE, record_id, actor)


@router.put("/invoices/{record_id}")
async def update_invoice(record_id: PositiveID, body: InvoiceDetails, store: Store, actor: Finance):
    return await use_case.update_invoice(store, actor, record_id, body)


@router.patch("/invoices/{record_id}/status")
async def transition_invoice(
    record_id: PositiveID, body: InvoiceTransition, store: Store, actor: Documents
):
    return await use_case.transition_invoice(store, actor, record_id, body)


for path, entity, writer, attachment in (
    ("/partners", Registry.PARTNER, docs_access, False),
    ("/invoice-customers", Registry.INVOICE_CUSTOMER, docs_access, False),
    ("/contracts", Registry.CONTRACT, docs_access, True),
    ("/customs-entries", Registry.CUSTOMS, docs_access, True),
    ("/invoices", Registry.INVOICE, finance_access, True),
):
    router.include_router(record_routes(path, entity, docs_access, writer, attachments=attachment))
