"""Phân hệ chứng từ: dữ liệu gốc, tờ khai, hợp đồng, hóa đơn và luồng duyệt."""

from datetime import datetime, timezone
from decimal import Decimal

from application.application.services.ho_so import create, load, save
from application.application.services.tinh_tri_gia import estimate, invoice_totals
from application.domain.ngoai_le import UseCaseError
from application.domain.policies.chung_tu import (
    CONTRACT_FINANCE,
    CONTRACT_FLOW,
    INVOICE_FINANCE,
    INVOICE_FLOW,
)
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.cau_hinh import get_settings


async def create_master(store, entity, actor, body):
    data = body.model_dump(mode="json", exclude={"code", "customer_id"})
    if entity == Registry.PARTNER:
        data["sale_id"] = actor["id"] if actor["role"] == "SALE" else None
    row = await create(
        store,
        entity,
        actor,
        data,
        code=body.code,
        customer=body.customer_id,
        status="ACTIVE" if body.active else "INACTIVE",
    )
    await store.commit()
    return row


async def update_master(store, entity, actor, record_id, body):
    row = await load(store, entity, record_id, actor, write=True)
    data = body.model_dump(mode="json")
    if entity == Registry.PARTNER:
        if (
            actor["role"] == "SALE"
            and row["customer_id"] is None
            and row["data"].get("sale_id") != actor["id"]
        ):
            raise UseCaseError(403, "Đối tác dùng chung do ADMIN quản lý")
        data["sale_id"] = row["data"].get("sale_id")
    updated = await save(
        store, entity, row, actor, data, status="ACTIVE" if body.active else "INACTIVE"
    )
    await store.commit()
    return updated


async def deactivate_master(store, entity, actor, record_id):
    row = await load(store, entity, record_id, actor, write=True)
    if (
        entity == Registry.PARTNER
        and actor["role"] == "SALE"
        and row["customer_id"] is None
        and row["data"].get("sale_id") != actor["id"]
    ):
        raise UseCaseError(403, "Đối tác dùng chung do ADMIN quản lý")
    if row["status"] == "INACTIVE":
        return row
    result = await save(
        store,
        entity,
        row,
        actor,
        {**row["data"], "active": False},
        status="INACTIVE",
        action="DEACTIVATE",
    )
    await store.commit()
    return result


async def set_lcc(store, vehicle, actor, body):
    key = f"{vehicle}-{body.effective_date.isoformat()}"
    data = {**body.model_dump(mode="json"), "vehicle": vehicle}
    old = await store.find(Registry.LCC, key)
    if old is not None:
        row = await load(store, Registry.LCC, old["id"], actor, write=True)
        result = await save(store, Registry.LCC, row, actor, data)
    else:
        result = await create(store, Registry.LCC, actor, data, code=key)
    await store.commit()
    return result


async def evaluate(store, body):
    lcc = body.lcc_vnd or Decimal(0)
    selected_code = None
    if body.vehicle:
        today = datetime.now(timezone.utc).date()
        rate = await store.effective_lcc(body.vehicle, today)
        if not rate:
            raise UseCaseError(422, "Chưa có mức LCC hiệu lực cho phương tiện này")
        lcc = Decimal(rate["data"]["amount_vnd"])
        selected_code = rate["code"]
    return {**estimate(body, lcc), "lcc_code": selected_code, "usd_to_vnd": str(body.usd_to_vnd)}


async def validate_customs(store, actor, body, customer_id):
    for pid, kind in ((body.exporter_id, "EXPORTER"), (body.importer_id, "IMPORTER")):
        partner = await load(store, Registry.PARTNER, pid, actor)
        if (
            partner["data"]["partner_type"] != kind
            or partner["status"] != "ACTIVE"
            or partner["customer_id"] not in (None, customer_id)
        ):
            raise UseCaseError(422, f"Đối tác {kind} không phù hợp hoặc đã ngừng hoạt động")
    for line in body.items:
        unit = await store.find(Registry.CATALOG, f"UNIT:{line.unit_code}")
        if unit is None or unit["status"] != "ACTIVE":
            raise UseCaseError(422, f"Đơn vị tính {line.unit_code} không hợp lệ")
        if line.product_id is not None:
            product = await load(store, Registry.PRODUCT, line.product_id, actor)
            if (
                product["customer_id"] not in (None, customer_id)
                or product["status"] != "DECLARED"
                or not product["data"]["active"]
                or product["data"]["hs_code"] != line.hs_code
            ):
                raise UseCaseError(422, "SKU phải đang hoạt động, đã khai và khớp khách/mã HS")


async def create_customs(store, actor, body):
    await validate_customs(store, actor, body, body.customer_id)
    data = body.model_dump(mode="json", exclude={"customer_id", "declaration_number"})
    data["valuation"] = estimate(body, body.lcc_vnd)
    row = await create(
        store,
        Registry.CUSTOMS,
        actor,
        data,
        code=body.declaration_number,
        customer=body.customer_id,
        status="CLEARED",
    )
    await store.commit()
    return row


async def amend_customs(store, actor, record_id, body):
    row = await load(store, Registry.CUSTOMS, record_id, actor, write=True)
    await validate_customs(store, actor, body, row["customer_id"])
    result = await save(
        store,
        Registry.CUSTOMS,
        row,
        actor,
        {
            **body.model_dump(mode="json"),
            "valuation": estimate(body, body.lcc_vnd),
        },
        action="AMEND_DECLARATION",
    )
    await store.commit()
    return result


def invoice_customer_snapshot(row):
    data = row["data"]
    return {
        key: data.get(key)
        for key in ("name", "party_type", "tax_code", "representative", "address")
    }


async def create_contract(store, actor, body):
    customer = await load(store, Registry.INVOICE_CUSTOMER, body.invoice_customer_id, actor)
    if customer["status"] != "ACTIVE":
        raise UseCaseError(409, "Khách hàng hóa đơn đã ngừng hoạt động")
    series = f"HD-{body.issued_on.year}"
    number = await store.next_number(series)
    data = {
        **body.model_dump(mode="json", exclude={"invoice_customer_id"}),
        "invoice_customer": invoice_customer_snapshot(customer),
    }
    row = await create(
        store,
        Registry.CONTRACT,
        actor,
        data,
        status="DRAFT",
        code=f"{series}-{number:06d}",
        customer=customer["customer_id"],
        parent=customer["id"],
    )
    await store.commit()
    return row


async def update_contract(store, actor, record_id, body):
    row = await load(store, Registry.CONTRACT, record_id, actor, write=True)
    if row["status"] != "DRAFT":
        raise UseCaseError(409, "Chỉ sửa hợp đồng đang soạn")
    if body.issued_on.year != int(row["code"].split("-")[1]):
        raise UseCaseError(422, "Không thể đổi năm phát hành sau khi đã cấp số")
    updated = await save(
        store,
        Registry.CONTRACT,
        row,
        actor,
        {
            **body.model_dump(mode="json"),
            "invoice_customer": row["data"]["invoice_customer"],
        },
    )
    await store.commit()
    return updated


async def check_approval(store, actor, permissions):
    if actor["role"] in {"ADMIN", "MANAGER"}:
        return
    raise UseCaseError(403, "Chỉ ADMIN hoặc Quản lý được duyệt chứng từ")


def check_step_role(actor, allowed):
    if actor["role"] not in allowed:
        raise UseCaseError(403, "Vai trò không được xử lý bước chứng từ này")


async def attachment_required(store, entity, record_id, attachment_id):
    if attachment_id is None:
        raise UseCaseError(422, "Cần chọn attachment_id của tài liệu tương ứng")
    if await store.file(entity, record_id, attachment_id) is None:
        raise UseCaseError(404, "Không tìm thấy file của hồ sơ này")
    return attachment_id


async def transition_contract(store, actor, record_id, body):
    row = await load(store, Registry.CONTRACT, record_id, actor, write=True)
    status = body.status
    if status == row["status"]:
        return row
    if status == "CANCELLED":
        check_step_role(actor, {"ADMIN", "MANAGER", "SALE"})
        if (
            row["status"] not in {"DRAFT", "PENDING_SALES_APPROVAL", "SALES_APPROVED"}
            or not body.note
        ):
            raise UseCaseError(409, "Chỉ hủy hợp đồng trước khi ký và phải ghi lý do")
    elif status not in CONTRACT_FLOW.get(row["status"], ()):
        raise UseCaseError(409, "Chuyển trạng thái hợp đồng không hợp lệ")
    elif status == "SALES_APPROVED":
        await check_approval(store, actor, ("SALES_DIRECTOR", "SALES_DEPUTY"))
    elif status == "DIRECTOR_SIGNED":
        await check_approval(store, actor, ("GENERAL_DIRECTOR",))
        await attachment_required(store, Registry.CONTRACT, record_id, body.attachment_id)
    elif status in CONTRACT_FINANCE:
        check_step_role(actor, {"ADMIN", "MANAGER"})
    else:
        check_step_role(actor, {"ADMIN", "MANAGER", "SALE"})
    data = {**row["data"], "last_status_note": body.note}
    if status == "DIRECTOR_SIGNED":
        data["signed_attachment_id"] = body.attachment_id
    elif status == "SENT_TO_CUSTOMER":
        data["published_attachment_id"] = data["signed_attachment_id"]
    elif status == "CUSTOMER_RETURNED":
        data["customer_attachment_id"] = await attachment_required(
            store, Registry.CONTRACT, record_id, body.attachment_id
        )
    updated = await save(store, Registry.CONTRACT, row, actor, data, status=status, action="STATUS")
    await store.commit()
    return updated


async def invoice_data(store, actor, body, customer_id):
    references = []
    for entry_id in body.customs_entry_ids:
        entry = await load(store, Registry.CUSTOMS, entry_id, actor)
        if entry["customer_id"] != customer_id:
            raise UseCaseError(422, "Tờ khai phải thuộc cùng khách hàng")
        references.append(
            {
                "id": entry_id,
                "number": entry["code"],
                "lot_code": entry["data"]["lot_code"],
                "valuation": entry["data"]["valuation"]["totals"],
            }
        )
    return {
        **body.model_dump(mode="json", exclude={"contract_id"}),
        "reference_snapshot": references,
        "totals": invoice_totals(body.items),
    }


async def create_invoice(store, actor, body):
    contract = await load(store, Registry.CONTRACT, body.contract_id, actor)
    if contract["status"] not in {"ACCOUNTING_RECEIVED", "ARCHIVED"}:
        raise UseCaseError(409, "Kế toán chưa tiếp nhận hợp đồng")
    data = await invoice_data(store, actor, body, contract["customer_id"])
    data["invoice_customer"] = contract["data"]["invoice_customer"]
    row = await create(
        store,
        Registry.INVOICE,
        actor,
        data,
        status="WAITING",
        customer=contract["customer_id"],
        parent=contract["id"],
    )
    await store.commit()
    return row


async def update_invoice(store, actor, record_id, body):
    row = await load(store, Registry.INVOICE, record_id, actor, write=True)
    if row["status"] not in {"WAITING", "DRAFT"}:
        raise UseCaseError(409, "Chỉ sửa yêu cầu hoặc hóa đơn nháp")
    data = await invoice_data(store, actor, body, row["customer_id"])
    if get_settings().receivables_enabled:
        finance = store.receivables(actor)
        used = await finance.db.scalar(
            "SELECT COALESCE(SUM(amount),0) FROM phan_bo_hoa_don WHERE invoice_id=:id AND status='ACTIVE'",
            id=record_id,
        )
        if used > Decimal(data["totals"]["total_vnd"]):
            raise UseCaseError(409, "Tổng mới nhỏ hơn số tiền đã gắn đơn mua")
    updated = await save(
        store,
        Registry.INVOICE,
        row,
        actor,
        {
            **data,
            "invoice_customer": row["data"]["invoice_customer"],
        },
    )
    await store.commit()
    return updated


async def transition_invoice(store, actor, record_id, body):
    row = await load(store, Registry.INVOICE, record_id, actor, write=True)
    status = body.status
    if status == row["status"]:
        if (
            status == "OFFICIAL"
            and body.official_number
            and body.official_number != row["data"]["official_number"]
        ):
            raise UseCaseError(409, "Hóa đơn đã được cấp số khác")
        return row
    if status != "OFFICIAL" and (body.official_number or body.issued_on):
        raise UseCaseError(422, "Chỉ nhập số và ngày xuất ở bước OFFICIAL")
    data = {**row["data"], "last_status_note": body.note}
    if status == "CANCELLED":
        check_step_role(actor, {"ADMIN", "MANAGER"})
        if (
            row["status"] in {"OFFICIAL", "SENT_TO_CUSTOMER", "RETURNED_TO_ACCOUNTING", "COMPLETED"}
            or not body.note
        ):
            raise UseCaseError(
                409, "Chỉ hủy hồ sơ nội bộ trước khi ghi nhận đã phát hành và cần lý do"
            )
    elif status not in INVOICE_FLOW.get(row["status"], ()):
        raise UseCaseError(409, "Chuyển trạng thái hóa đơn không hợp lệ")
    elif status == "SALES_APPROVED":
        await check_approval(store, actor, ("SALES_REVIEW",))
    elif status == "DIRECTOR_APPROVED":
        await check_approval(store, actor, ("GENERAL_DIRECTOR",))
    elif status in INVOICE_FINANCE:
        check_step_role(actor, {"ADMIN", "MANAGER"})
    else:
        check_step_role(actor, {"ADMIN", "MANAGER", "SALE"})
    if get_settings().receivables_enabled and status == "CANCELLED":
        finance = store.receivables(actor)
        await finance.db.execute(
            "UPDATE phan_bo_hoa_don SET status='VOID' WHERE invoice_id=:id", id=record_id
        )
        await finance.audit("invoices", record_id, "VOID_ORDER_ALLOCATIONS", {"reason": body.note})
    if status == "OFFICIAL":
        if body.official_number is None or body.issued_on is None:
            raise UseCaseError(422, "Cần số hóa đơn và ngày phát hành thực tế")
        data["official_attachment_id"] = await attachment_required(
            store, Registry.INVOICE, record_id, body.attachment_id
        )
        await store.reserve_invoice_number(row["id"], body.official_number)
        data.update(official_number=body.official_number, issued_on=body.issued_on.isoformat())
    if status == "SENT_TO_CUSTOMER":
        data["published_attachment_id"] = data["official_attachment_id"]
    updated = await save(store, Registry.INVOICE, row, actor, data, status=status, action="STATUS")
    await store.commit()
    return updated
