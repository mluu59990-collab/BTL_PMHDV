"""Adapter hồ sơ: mọi truy cập dữ liệu đều gọi stored procedure."""

import json
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.db.thu_tuc import procedure_statement

PARENT_ENTITIES = {
    Registry.TRACKING: Registry.PURCHASE,
    Registry.CONTRACT: Registry.INVOICE_CUSTOMER,
    Registry.INVOICE: Registry.CONTRACT,
}


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def read_rows(result, entity=None):
    rows = []
    for row in result.mappings():
        record = dict(row)
        if entity == Registry.PRODUCT:
            record.pop("parent_id", None)
        for key, value in record.items():
            if key in {"data", "payload"} and isinstance(value, str):
                record[key] = json.loads(value)
            elif isinstance(value, datetime):
                record[key] = value.replace(tzinfo=timezone.utc).isoformat()
        rows.append(record)
    return rows


def read_one(result, entity=None):
    """Đọc một bản ghi và chuẩn hóa JSON/thời gian như danh sách."""
    return next(iter(read_rows(result, entity)), None)


class MySQLCmsStore:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _call(self, statement: str, **params):
        try:
            return await self.session.execute(procedure_statement(statement), params)
        except IntegrityError as exc:
            if exc.orig.args and exc.orig.args[0] in (1062, 1452):
                raise UseCaseError(409, "Mã đã tồn tại hoặc dữ liệu liên kết đã thay đổi") from exc
            raise

    async def get(self, entity: Registry, record_id: int, *, lock: bool = False):
        result = await self._call(
            "CALL sp_record_get(:entity,:id,:lock)", entity=entity.value, id=record_id, lock=lock
        )
        return read_one(result, entity)

    async def find(self, entity: Registry, code: str):
        result = await self._call(
            "CALL sp_record_find(:entity,:code)", entity=entity.value, code=code
        )
        return read_one(result, entity)

    async def list(
        self,
        entity: Registry,
        *,
        search=None,
        status=None,
        customer=None,
        parent=None,
        actor=None,
        fields=None,
        ranges=(),
        item_hs_code=None,
        published_only=False,
        limit=50,
        offset=0,
    ):
        field_filters = [
            {"path": "$." + name, "value": str(value)}
            for name, value in (fields or {}).items()
            if value is not None
        ]
        range_filters = [
            {
                "path": "$." + name,
                "lower": lower.isoformat() if lower is not None else None,
                "upper": upper.isoformat() if upper is not None else None,
            }
            for name, lower, upper in ranges
            if lower is not None or upper is not None
        ]
        return read_rows(
            await self._call(
                "CALL sp_record_list(:entity,:search,:status,:customer,:parent,:sale,:fields,:ranges,:hs,:published,:limit,:offset)",
                entity=entity.value,
                search=search or None,
                status=status,
                customer=customer,
                parent=parent,
                sale=actor["id"] if actor and actor["role"] == "SALE" else None,
                fields=_json(field_filters),
                ranges=_json(range_filters),
                hs=item_hs_code,
                published=published_only,
                limit=limit,
                offset=offset,
            ),
            entity,
        )

    async def insert(self, entity, code, status, actor, data, customer=None, parent=None):
        result = await self._call(
            "CALL sp_record_insert(:entity,:code,:status,:actor,:customer,:parent_entity,:parent,:data)",
            entity=entity.value,
            code=code,
            status=status,
            actor=actor,
            customer=customer,
            parent_entity=PARENT_ENTITIES[entity].value if parent is not None else None,
            parent=parent,
            data=_json(data),
        )
        return result.scalar_one()

    async def update(self, entity, record_id, status, data):
        await self._call(
            "CALL sp_record_update(:entity,:id,:status,:data)",
            entity=entity.value,
            id=record_id,
            status=status,
            data=_json(data),
        )

    async def customer(self, customer_id, *, lock=False):
        result = await self._call("CALL sp_record_customer(:id,:lock)", id=customer_id, lock=lock)
        return read_one(result)

    async def event(self, entity, record_id, actor, action, payload):
        await self._call(
            "CALL sp_record_event(:entity,:id,:actor,:action,:payload)",
            entity=entity.value if isinstance(entity, Registry) else entity,
            id=record_id,
            actor=actor,
            action=action,
            payload=_json(payload),
        )

    async def history(self, entity, record_id, limit, offset):
        return read_rows(
            await self._call(
                "CALL sp_record_history(:entity,:id,:limit,:offset)",
                entity=entity.value if isinstance(entity, Registry) else entity,
                id=record_id,
                limit=limit,
                offset=offset,
            )
        )

    async def create_purchase_shipment(self, order, actor, recipient, fee):
        items = [
            {"name": item["name"], "quantity": item["quantity"], "note": item.get("note")}
            for item in order["data"]["items"]
        ]
        result = await self._call(
            "CALL sp_create_order(:actor,:code,:customer,:recipient_name,:recipient_phone,:recipient_address,:fee,:note,:items)",
            actor=actor,
            code="DH" + uuid4().hex.upper(),
            customer=order["customer_id"],
            **recipient,
            fee=fee,
            note=None,
            items=_json(items),
        )
        return read_rows(result)[0]

    async def link_shipment(self, purchase_id, shipment_id):
        await self._call(
            "CALL sp_record_link_shipment(:purchase,:shipment)",
            purchase=purchase_id,
            shipment=shipment_id,
        )

    async def shipment(self, shipment_id):
        result = await self._call("CALL sp_record_shipment(:id)", id=shipment_id)
        return read_one(result)

    async def purchase_shipment(self, purchase_id):
        rows = read_rows(await self._call("CALL sp_record_purchase_shipments(:id)", id=purchase_id))
        if not rows:
            return None
        shipment = rows[0]
        shipment["packages"] = read_rows(
            await self._call("CALL sp_record_shipment_packages(:id)", id=shipment["id"])
        )
        countries = await self._call("CALL sp_record_shipment_countries(:id)", id=shipment["id"])
        shipment["visited_countries"] = sorted(countries.scalars().all())
        return shipment

    async def reserve_invoice_number(self, invoice_id, number):
        await self._call("CALL sp_record_invoice_number(:id,:number)", id=invoice_id, number=number)

    async def commit(self):
        await self.session.commit()

    async def purchase_payment_summary(self, actor, purchase_id):
        result = await self._call(
            "CALL sp_purchase_payment_summary(:actor,:purchase)", actor=actor, purchase=purchase_id
        )
        return dict(result.mappings().one())
