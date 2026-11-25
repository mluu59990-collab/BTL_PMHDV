"""Tạo/sửa một hồ sơ sản phẩm, kiểm tra phạm vi khách hàng."""

from application.application.services.ho_so import create, load, save
from application.domain.ports.luu_ho_so import Registry


async def create_product(store, actor, body):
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
