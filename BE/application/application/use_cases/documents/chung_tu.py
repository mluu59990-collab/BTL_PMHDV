"""Phân hệ chứng từ: dữ liệu gốc, tờ khai, hợp đồng, hóa đơn và luồng duyệt."""

from uuid import uuid4

from application.application.services.ho_so import create, load, save
from application.application.services.tinh_tri_gia import estimate, invoice_totals
from application.domain.ngoai_le import UseCaseError
from application.domain.policies.chung_tu import CONTRACT_FLOW, INVOICE_FLOW
from application.domain.ports.luu_ho_so import Registry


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
            and (row["data"].get("sale_id") != actor["id"])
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
        and (row["customer_id"] is None)
        and (row["data"].get("sale_id") != actor["id"])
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
        if line.product_id is not None:
            product = await load(store, Registry.PRODUCT, line.product_id, actor)
            if (
                product["customer_id"] not in (None, customer_id)
                or product["status"] != "DECLARED"
                or (not product["data"]["active"])
                or (product["data"]["hs_code"] != line.hs_code)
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
        {**body.model_dump(mode="json"), "valuation": estimate(body, body.lcc_vnd)},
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
        code=f"{series}-{uuid4().hex.upper()}",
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
        {**body.model_dump(mode="json"), "invoice_customer": row["data"]["invoice_customer"]},
    )
    await store.commit()
    return updated


def check_step_role(actor, allowed):
    if actor["role"] not in allowed:
        raise UseCaseError(403, "Vai trò không được xử lý bước chứng từ này")


async def transition_contract(store, actor, record_id, body):
    row = await load(store, Registry.CONTRACT, record_id, actor, write=True)
    status = body.status
    if status == row["status"]:
        return row
    if status == "CANCELLED":
        if row["status"] != "DRAFT" or not body.note:
            raise UseCaseError(409, "Chỉ hủy hợp đồng nháp và cần lý do")
    elif status not in CONTRACT_FLOW.get(row["status"], ()):
        raise UseCaseError(409, "Chuyển trạng thái hợp đồng không hợp lệ")
    if status in {"SIGNED", "ARCHIVED"}:
        check_step_role(actor, {"ADMIN", "MANAGER"})
    data = {**row["data"], "last_status_note": body.note}
    result = await save(store, Registry.CONTRACT, row, actor, data, status=status, action="STATUS")
    await store.commit()
    return result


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
    if contract["status"] not in {"CUSTOMER_RETURNED", "ARCHIVED"}:
        raise UseCaseError(409, "Hợp đồng cần ở bước khách đã trả hoặc đã lưu trữ")
    data = await invoice_data(store, actor, body, contract["customer_id"])
    data["invoice_customer"] = contract["data"]["invoice_customer"]
    row = await create(
        store,
        Registry.INVOICE,
        actor,
        data,
        status="DRAFT",
        customer=contract["customer_id"],
        parent=contract["id"],
    )
    await store.commit()
    return row


async def update_invoice(store, actor, record_id, body):
    row = await load(store, Registry.INVOICE, record_id, actor, write=True)
    if row["status"] not in {"DRAFT"}:
        raise UseCaseError(409, "Chỉ sửa hóa đơn nháp")
    data = await invoice_data(store, actor, body, row["customer_id"])
    updated = await save(
        store,
        Registry.INVOICE,
        row,
        actor,
        {**data, "invoice_customer": row["data"]["invoice_customer"]},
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
            and (body.official_number != row["data"]["official_number"])
        ):
            raise UseCaseError(409, "Hóa đơn đã được cấp số khác")
        return row
    if status != "OFFICIAL" and (body.official_number or body.issued_on):
        raise UseCaseError(422, "Chỉ nhập số và ngày xuất ở bước OFFICIAL")
    if status == "CANCELLED":
        if row["status"] != "DRAFT" or not body.note:
            raise UseCaseError(409, "Chỉ hủy hóa đơn nháp và cần lý do")
    elif status not in INVOICE_FLOW.get(row["status"], ()):
        raise UseCaseError(409, "Chuyển trạng thái hóa đơn không hợp lệ")
    if status in {"OFFICIAL", "COMPLETED", "CANCELLED"}:
        check_step_role(actor, {"ADMIN", "MANAGER"})
    data = {**row["data"], "last_status_note": body.note}
    if status == "OFFICIAL":
        if body.official_number is None or body.issued_on is None:
            raise UseCaseError(422, "Cần số hóa đơn và ngày phát hành")
        await store.reserve_invoice_number(record_id, body.official_number)
        data.update(official_number=body.official_number, issued_on=body.issued_on.isoformat())
    result = await save(store, Registry.INVOICE, row, actor, data, status=status, action="STATUS")
    await store.commit()
    return result
