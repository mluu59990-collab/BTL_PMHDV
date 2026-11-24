"""Duy trì danh mục và SKU, kiểm tra hiệu lực ủy quyền và phạm vi khách."""

from datetime import datetime, timezone

from application.application.services.ho_so import create, load, save
from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import Registry


def catalog_code(kind, code):
    if kind == "COUNTRY" and (not code.isascii() or not code.isalpha() or len(code) != 2):
        raise UseCaseError(422, "Mã nước cần hai chữ cái, ví dụ VN hoặc CN")
    return f"{kind}:{code}"


async def put_catalog(store, kind, code, actor, body):
    key = catalog_code(kind, code)
    data = {"kind": kind, "entry_code": code, **body.model_dump(mode="json")}
    status = "ACTIVE" if body.active else "INACTIVE"
    row = await store.find(Registry.CATALOG, key)
    if row:
        row = await load(store, Registry.CATALOG, row["id"], actor, write=True)
        row = await save(store, Registry.CATALOG, row, actor, data, status=status)
    else:
        row = await create(store, Registry.CATALOG, actor, data, code=key, status=status)
    await store.commit()
    return row


def brand_effectiveness(row, on):
    today = (on or datetime.now(timezone.utc).date()).isoformat()
    data = row["data"]
    if not data["active"]:
        return "INACTIVE"
    if today < data["valid_from"]:
        return "UPCOMING"
    return "ACTIVE" if today <= data["valid_to"] else "EXPIRED"


async def list_brands(store, actor, *, valid_on=None, **filters):
    ranges = filters.pop("ranges", ())
    if valid_on is not None:
        ranges = (*ranges, ("valid_from", None, valid_on), ("valid_to", valid_on, None))
    rows = await store.list(Registry.BRAND, actor=actor, ranges=ranges, **filters)
    return [dict(row, effectiveness=brand_effectiveness(row, valid_on)) for row in rows]


async def create_brand(store, actor, body):
    data = body.model_dump(mode="json", exclude={"code", "customer_id"})
    row = await create(
        store,
        Registry.BRAND,
        actor,
        data,
        customer=body.customer_id,
        code=body.code,
        status="ACTIVE" if body.active else "INACTIVE",
    )
    await store.commit()
    return dict(row, effectiveness=brand_effectiveness(row, None))


async def update_brand(store, record_id, actor, body):
    row = await load(store, Registry.BRAND, record_id, actor, write=True)
    updated = await save(
        store,
        Registry.BRAND,
        row,
        actor,
        body.model_dump(mode="json"),
        status="ACTIVE" if body.active else "INACTIVE",
    )
    await store.commit()
    return dict(updated, effectiveness=brand_effectiveness(updated, None))


async def validate_references(store, actor, body, customer_id):
    for kind, code in (
        ("COUNTRY", body.country_code),
        ("UNIT", body.unit_code),
        ("CATEGORY", body.category_code),
        ("PACKAGE_TYPE", body.package_type_code),
    ):
        if code is None:
            continue
        entry = await store.find(Registry.CATALOG, catalog_code(kind, code))
        if entry is None or entry["status"] != "ACTIVE":
            raise UseCaseError(422, f"Danh mục {kind} {code} không tồn tại hoặc đã ngừng hoạt động")
    if body.brand_right_id:
        right = await load(store, Registry.BRAND, body.brand_right_id, actor)
        if right["customer_id"] is not None and right["customer_id"] != customer_id:
            raise UseCaseError(422, "Ủy quyền thương hiệu thuộc khách hàng khác")
        if body.brand is None or body.brand.casefold() != right["data"]["brand"].casefold():
            raise UseCaseError(422, "Tên thương hiệu không khớp hồ sơ ủy quyền")
        if (
            body.declaration_status == "DECLARED"
            and brand_effectiveness(right, body.clearance_date) != "ACTIVE"
        ):
            raise UseCaseError(422, "Ủy quyền thương hiệu không có hiệu lực vào ngày khai báo")


async def create_product(store, actor, body):
    await validate_references(store, actor, body, body.customer_id)
    row = await create(
        store,
        Registry.PRODUCT,
        actor,
        body.model_dump(mode="json", exclude={"customer_id", "sku"}),
        code=body.sku,
        status=body.declaration_status,
        customer=body.customer_id,
    )
    await store.commit()
    return row


async def update_product(store, record_id, actor, body):
    row = await load(store, Registry.PRODUCT, record_id, actor, write=True)
    await validate_references(store, actor, body, row["customer_id"])
    updated = await save(
        store,
        Registry.PRODUCT,
        row,
        actor,
        body.model_dump(mode="json"),
        status=body.declaration_status,
    )
    await store.commit()
    return updated
