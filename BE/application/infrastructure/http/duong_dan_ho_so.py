"""Endpoint lịch sử dùng chung cho hồ sơ nghiệp vụ."""

from fastapi import APIRouter, Depends

from application.application.services import ho_so as cms_records
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.http.phu_thuoc_ho_so import Limit, Offset, Store


def record_routes(prefix, entity: Registry, reader):
    router = APIRouter(prefix=prefix)
    suffix = entity.value

    @router.get("/{record_id}/history", name=f"{suffix}_history")
    async def history(
        record_id: PositiveID,
        store: Store,
        actor=Depends(reader),
        limit: Limit = 50,
        offset: Offset = 0,
    ):
        return await cms_records.history(store, entity, record_id, actor, limit, offset)

    return router
