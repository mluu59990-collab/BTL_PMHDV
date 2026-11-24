"""Đọc và ghi các loại hồ sơ CMS trong MySQL."""

import json
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from application.domain.ngoai_le import UseCaseError
from application.domain.ports.luu_ho_so import Registry

RECORD_FIELDS = (
    "r.id,r.code,r.status,r.customer_id,r.parent_id,r.actor_id,r.data,r.created_at,r.updated_at"
)
PARENT_ENTITIES = {
    Registry.TRACKING: Registry.PURCHASE,
    Registry.CONTRACT: Registry.INVOICE_CUSTOMER,
    Registry.INVOICE: Registry.CONTRACT,
}


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _rows(result):
    rows = []
    for row in result.mappings():
        record = dict(row)
        for key, value in record.items():
            if key in {"data", "payload"} and isinstance(value, str):
                record[key] = json.loads(value)
            elif isinstance(value, datetime):
                record[key] = value.replace(tzinfo=timezone.utc).isoformat()
        rows.append(record)
    return rows


class MySQLCmsStore:
    def __init__(self, session: AsyncSession):
        self.session = session

    def receivables(self, actor):
        from application.application.use_cases.finance.cong_no import Receivables
        from application.infrastructure.db.cong_no import ReceivableStore

        return Receivables(ReceivableStore(self.session), actor)

    async def _execute(self, statement: str, **params):
        try:
            return await self.session.execute(text(statement), params)
        except IntegrityError as exc:
            if exc.orig.args and exc.orig.args[0] in (1062, 1452):
                raise UseCaseError(409, "Mã đã tồn tại hoặc dữ liệu liên kết đã thay đổi") from exc
            raise

    async def get(self, entity: Registry, record_id: int, *, lock: bool = False):
        suffix = " FOR UPDATE" if lock else ""
        result = await self._execute(
            f"SELECT {RECORD_FIELDS} FROM ho_so r WHERE r.entity=:entity AND r.id=:id{suffix}",
            entity=entity.value,
            id=record_id,
        )
        return next(iter(_rows(result)), None)

    async def find(self, entity: Registry, code: str):
        result = await self._execute(
            f"SELECT {RECORD_FIELDS} FROM ho_so r WHERE r.entity=:entity AND r.code=:code",
            entity=entity.value,
            code=code,
        )
        return next(iter(_rows(result)), None)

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
        clauses = ["r.entity=:entity"]
        params = {"entity": entity.value, "limit": limit, "offset": offset}
        if search:
            clauses.append("(LOCATE(:q, r.code) > 0 OR LOCATE(:q, CAST(r.data AS CHAR)) > 0)")
            params["q"] = search
        for column, value in (("status", status), ("customer_id", customer), ("parent_id", parent)):
            if value is not None:
                clauses.append(f"r.{column}=:{column}")
                params[column] = value
        if actor and actor["role"] == "SALE":
            owner_field = "ma_nhan_vien_phu_trach"
            clauses.append(
                f"(r.customer_id IS NULL OR EXISTS(SELECT 1 FROM khach_hang c "
                f"WHERE c.ma=r.customer_id AND c.{owner_field}=:actor))"
            )
            params["actor"] = actor["id"]
        if item_hs_code is not None:
            clauses.append(
                "JSON_CONTAINS(JSON_EXTRACT(r.data,'$.items[*].hs_code'), JSON_QUOTE(:hs))"
            )
            params["hs"] = item_hs_code
        if published_only:
            clauses.append("JSON_EXTRACT(r.data, '$.published_attachment_id') IS NOT NULL")
        for idx, (name, value) in enumerate((fields or {}).items()):
            if value is not None:
                clauses.append(f"JSON_UNQUOTE(JSON_EXTRACT(r.data,:key{idx}))=:value{idx}")
                params[f"key{idx}"] = "$." + name
                params[f"value{idx}"] = str(value)
        for idx, (name, lower, upper) in enumerate(ranges):
            if lower is not None:
                clauses.append(f"JSON_UNQUOTE(JSON_EXTRACT(r.data,:range{idx}))>=:lower{idx}")
                params[f"lower{idx}"] = lower.isoformat()
            if upper is not None:
                clauses.append(f"JSON_UNQUOTE(JSON_EXTRACT(r.data,:range{idx}))<=:upper{idx}")
                params[f"upper{idx}"] = upper.isoformat()
            if lower is not None or upper is not None:
                params[f"range{idx}"] = "$." + name
        filters = " AND ".join(clauses)
        return _rows(
            await self._execute(
                f"SELECT {RECORD_FIELDS} FROM ho_so r WHERE {filters} "
                "ORDER BY r.id DESC LIMIT :limit OFFSET :offset",
                **params,
            )
        )

    async def insert(self, entity, code, status, actor, data, customer=None, parent=None):
        result = await self._execute(
            "INSERT INTO ho_so(entity,code,status,actor_id,customer_id,parent_entity,parent_id,data) "
            "VALUES(:entity,:code,:status,:actor,:customer,:parent_entity,:parent,:data)",
            entity=entity.value,
            parent_entity=PARENT_ENTITIES[entity].value if parent is not None else None,
            code=code,
            status=status,
            actor=actor,
            customer=customer,
            parent=parent,
            data=_json(data),
        )
        return result.lastrowid

    async def update(self, entity, record_id, status, data):
        await self._execute(
            "UPDATE ho_so SET status=:status,data=:data,updated_at=UTC_TIMESTAMP(6) "
            "WHERE entity=:entity AND id=:id",
            entity=entity.value,
            status=status,
            data=_json(data),
            id=record_id,
        )

    async def customer(self, customer_id, *, lock=False):
        suffix = " FOR UPDATE" if lock else ""
        result = await self._execute(
            "SELECT ma AS id, dang_hoat_dong AS active, "
            "ma_nhan_vien_phu_trach AS sale_id FROM khach_hang WHERE ma=:id" + suffix,
            id=customer_id,
        )
        return next(iter(_rows(result)), None)

    async def event(self, entity, record_id, actor, action, payload):
        await self._execute(
            "INSERT INTO lich_su_ho_so(entity,record_id,actor_id,action,payload) "
            "VALUES(:entity,:id,:actor,:action,:payload)",
            entity=entity.value if isinstance(entity, Registry) else entity,
            id=record_id,
            actor=actor,
            action=action,
            payload=_json(payload),
        )

    async def history(self, entity, record_id, limit, offset):
        return _rows(
            await self._execute(
                "SELECT id,actor_id,action,payload,created_at FROM lich_su_ho_so WHERE entity=:entity "
                "AND record_id=:id ORDER BY id DESC LIMIT :limit OFFSET :offset",
                entity=entity.value if isinstance(entity, Registry) else entity,
                id=record_id,
                limit=limit,
                offset=offset,
            )
        )

    async def effective_lcc(self, vehicle, today):
        return next(
            iter(
                _rows(
                    await self._execute(
                        f"SELECT {RECORD_FIELDS} FROM ho_so r WHERE r.entity=:entity "
                        "AND r.status='ACTIVE' AND "
                        "JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.vehicle'))=:vehicle AND "
                        "JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.effective_date'))<=:today "
                        "ORDER BY JSON_UNQUOTE(JSON_EXTRACT(r.data,'$.effective_date')) DESC LIMIT 1",
                        entity=Registry.LCC.value,
                        vehicle=vehicle,
                        today=today.isoformat(),
                    )
                )
            ),
            None,
        )

    async def next_number(self, series):
        await self._execute(
            "INSERT INTO bo_dem_chung_tu(series,last_number) VALUES(:series,1) "
            "ON DUPLICATE KEY UPDATE last_number=last_number+1",
            series=series,
        )
        result = await self._execute(
            "SELECT last_number FROM bo_dem_chung_tu WHERE series=:series FOR UPDATE",
            series=series,
        )
        return result.scalar_one()

    async def set_approver(self, user, permission, enabled):
        if enabled:
            row = await self._execute(
                "SELECT ma FROM nguoi_dung WHERE ma=:id AND trang_thai='ACTIVE'", id=user
            )
            if row.scalar_one_or_none() is None:
                raise UseCaseError(404, "Tài khoản hoạt động không tồn tại")
            query = (
                "INSERT INTO quyen_duyet_chung_tu(user_id,permission) VALUES(:user,:permission) "
                "ON DUPLICATE KEY UPDATE permission=:permission"
            )
        else:
            query = (
                "DELETE FROM quyen_duyet_chung_tu WHERE user_id=:user AND permission=:permission"
            )
        await self._execute(query, user=user, permission=permission)

    async def can_approve(self, user, permission):
        row = await self._execute(
            "SELECT 1 FROM quyen_duyet_chung_tu WHERE user_id=:user AND permission=:permission",
            user=user,
            permission=permission,
        )
        return row.scalar_one_or_none() is not None

    async def create_purchase_shipment(self, order, actor, recipient):
        items = [
            {"name": item["name"], "quantity": item["quantity"], "note": item.get("note")}
            for item in order["data"]["items"]
        ]
        result = await self._execute(
            "CALL sp_create_order(:actor,:code,:customer,:recipient_name,:recipient_phone,"
            ":recipient_address,:fee,:note,:items)",
            actor=actor,
            code="DH" + uuid4().hex.upper(),
            customer=order["customer_id"],
            **recipient,
            fee=order["data"]["quote"]["shipping_fee_vnd"],
            note=None,
            items=_json(items),
        )
        return _rows(result)[0]

    async def link_shipment(self, purchase_id, shipment_id):
        await self._execute(
            "UPDATE ho_so SET shipment_id=:shipment WHERE entity=:entity AND id=:purchase",
            entity=Registry.PURCHASE.value,
            purchase=purchase_id,
            shipment=shipment_id,
        )

    async def shipment(self, shipment_id):
        row = await self._execute(
            "SELECT ma AS id,ma_khach_hang AS customer_id,ma_don AS order_code,trang_thai AS status "
            "FROM don_hang WHERE ma=:id",
            id=shipment_id,
        )
        return next(iter(_rows(row)), None)

    async def purchase_shipment(self, purchase_id):
        from application.infrastructure.cau_hinh import get_settings

        if get_settings().receivables_enabled:
            rows = await self._execute(
                "SELECT o.ma AS id,o.ma_don AS order_code,o.trang_thai AS status "
                "FROM don_hang o WHERE o.ma IN ("
                "SELECT shipment_id FROM lien_ket_van_chuyen WHERE purchase_id=:id "
                "UNION SELECT shipment_id FROM ho_so WHERE entity='purchase_orders' AND id=:id) ORDER BY o.ma",
                id=purchase_id,
            )
        else:
            rows = await self._execute(
                "SELECT o.ma AS id,o.ma_don AS order_code,o.trang_thai AS status FROM ho_so r "
                "JOIN don_hang o ON o.ma=r.shipment_id WHERE r.entity='purchase_orders' AND r.id=:id",
                id=purchase_id,
            )
        shipments = _rows(rows)
        if not shipments:
            return None
        for shipment in shipments:
            shipment["packages"] = _rows(
                await self._execute(
                    "SELECT ma AS id,ma_van_don AS tracking_code,trang_thai AS status FROM kien_hang "
                    "WHERE ma_don_hang=:id ORDER BY ma",
                    id=shipment["id"],
                )
            )
            countries = await self._execute(
                "SELECT DISTINCT w.ma_quoc_gia FROM lich_su_van_chuyen l "
                "JOIN kho_hang w ON w.ma=l.ma_kho_hang JOIN kien_hang p ON p.ma=l.ma_kien_hang "
                "WHERE p.ma_don_hang=:id AND l.trang_thai='IN_WAREHOUSE'",
                id=shipment["id"],
            )
            shipment["visited_countries"] = sorted(countries.scalars().all())
        result = dict(shipments[0])
        result["shipments"] = shipments
        result["packages"] = [package for shipment in shipments for package in shipment["packages"]]
        result["visited_countries"] = sorted(
            set.intersection(*(set(shipment["visited_countries"]) for shipment in shipments))
        )
        if not all(shipment["status"] == "DELIVERED" for shipment in shipments):
            result["status"] = next(
                shipment["status"] for shipment in shipments if shipment["status"] != "DELIVERED"
            )
        return result

    async def reserve_invoice_number(self, invoice_id, number):
        await self._execute(
            "UPDATE ho_so SET invoice_number=:number WHERE entity=:entity AND id=:id",
            entity=Registry.INVOICE.value,
            id=invoice_id,
            number=number,
        )

    async def attach(self, entity, record_id, actor, name, media, content):
        result = await self._execute(
            "INSERT INTO tep_dinh_kem(entity,record_id,actor_id,file_name,media_type,content) "
            "VALUES(:entity,:id,:actor,:name,:media,:content)",
            entity=entity.value,
            id=record_id,
            actor=actor,
            name=name,
            media=media,
            content=content,
        )
        return result.lastrowid

    async def files(self, entity, record_id, limit, offset):
        return _rows(
            await self._execute(
                "SELECT id,file_name,media_type,OCTET_LENGTH(content) AS size,actor_id,created_at "
                "FROM tep_dinh_kem WHERE entity=:entity AND record_id=:id ORDER BY id DESC "
                "LIMIT :limit OFFSET :offset",
                entity=entity.value,
                id=record_id,
                limit=limit,
                offset=offset,
            )
        )

    async def file(self, entity, record_id, file_id):
        result = await self._execute(
            "SELECT id,file_name,media_type,content FROM tep_dinh_kem "
            "WHERE entity=:entity AND record_id=:id AND id=:file",
            entity=entity.value,
            id=record_id,
            file=file_id,
        )
        return next(iter(_rows(result)), None)

    async def commit(self):
        await self.session.commit()
