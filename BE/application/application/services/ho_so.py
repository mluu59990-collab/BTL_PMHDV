"""Thao tác hồ sơ CMS có kiểm tra phạm vi và ghi lại lịch sử."""

import base64
import binascii
from uuid import uuid4

from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import CmsStore, Registry


async def customer_scope(store: CmsStore, customer_id: int | None, actor: dict, *, write=False):
    if customer_id is None:
        return
    row = await store.customer(customer_id, lock=write)
    role = actor["role"]
    if row is None or (role == "SALE" and row["sale_id"] != actor["id"]):
        raise UseCaseError(404, "Không tìm thấy khách hàng trong phạm vi truy cập")
    if write and not row["active"]:
        raise UseCaseError(409, "Khách hàng đã ngừng hoạt động")


async def load(store: CmsStore, entity: Registry, record_id: int, actor: dict, *, write=False):
    row = await store.get(entity, record_id)
    if row is None:
        raise UseCaseError(404, "Không tìm thấy hồ sơ trong phạm vi truy cập")
    await customer_scope(store, row["customer_id"], actor, write=write)
    if write:
        row = await store.get(entity, record_id, lock=True)
    return row


async def create(
    store, entity, actor, data, *, status="ACTIVE", code=None, customer=None, parent=None
):
    await customer_scope(store, customer, actor, write=True)
    record_id = await store.insert(
        entity, code or uuid4().hex.upper(), status, actor["id"], data, customer, parent
    )
    await store.event(entity, record_id, actor["id"], "CREATE", {"status": status, "data": data})
    return await store.get(entity, record_id)


async def save(store, entity, row, actor, data, *, status=None, action="UPDATE"):
    status = status or row["status"]
    await store.update(entity, row["id"], status, data)
    await store.event(
        entity,
        row["id"],
        actor["id"],
        action,
        {
            "from": row["status"],
            "to": status,
            "data": data,
        },
    )
    return await store.get(entity, row["id"])


async def history(store, entity, record_id, actor, limit, offset):
    await load(store, entity, record_id, actor)
    return {"items": await store.history(entity, record_id, limit, offset)}


def attachment_content(body):
    try:
        content = base64.b64decode(body.content_base64, validate=True)
    except (ValueError, binascii.Error):
        raise UseCaseError(422, "Nội dung file phải là Base64 hợp lệ") from None
    if not 1 <= len(content) <= 512 * 1024:
        raise UseCaseError(422, "File phải có dung lượng từ 1 đến 524288 byte")
    return content


async def upload(store, entity, record_id, actor, body):
    await load(store, entity, record_id, actor, write=True)
    content = attachment_content(body)
    file_id = await store.attach(
        entity, record_id, actor["id"], body.file_name, body.media_type, content
    )
    await store.event(
        entity, record_id, actor["id"], "ATTACH", {"file_id": file_id, "file_name": body.file_name}
    )
    await store.commit()
    return {"id": file_id, "file_name": body.file_name, "size": len(content)}


async def list_files(store, entity, record_id, actor, limit, offset):
    await load(store, entity, record_id, actor)
    return {"items": await store.files(entity, record_id, limit, offset)}


async def download(store, entity, record_id, file_id, actor):
    await load(store, entity, record_id, actor)
    file = await store.file(entity, record_id, file_id)
    if file is None:
        raise UseCaseError(404, "Không tìm thấy file")
    return file
