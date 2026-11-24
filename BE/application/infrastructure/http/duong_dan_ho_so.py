"""Các endpoint lịch sử và file đính kèm dùng chung cho hồ sơ CMS."""

from urllib.parse import quote

from fastapi import APIRouter, Depends, Response

from application.application.services import ho_so as cms_records
from application.domain.models.common.kiem_tra import PositiveID
from application.domain.models.common.kieu_dung_chung import AttachmentInput
from application.domain.ports.luu_ho_so import Registry
from application.infrastructure.http.phu_thuoc_ho_so import Limit, Offset, Store


def record_routes(prefix, entity: Registry, reader, writer, *, attachments=False):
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

    if attachments:

        @router.get("/{record_id}/attachments", name=f"{suffix}_attachments")
        async def files(
            record_id: PositiveID,
            store: Store,
            actor=Depends(reader),
            limit: Limit = 50,
            offset: Offset = 0,
        ):
            return await cms_records.list_files(store, entity, record_id, actor, limit, offset)

        @router.post("/{record_id}/attachments", name=f"{suffix}_add_attachment", status_code=201)
        async def upload(
            record_id: PositiveID, body: AttachmentInput, store: Store, actor=Depends(writer)
        ):
            return await cms_records.upload(store, entity, record_id, actor, body)

        @router.get("/{record_id}/attachments/{file_id}", name=f"{suffix}_download_attachment")
        async def download(
            record_id: PositiveID, file_id: PositiveID, store: Store, actor=Depends(reader)
        ):
            file = await cms_records.download(store, entity, record_id, file_id, actor)
            return Response(
                file["content"],
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": "attachment; filename*=UTF-8''"
                    + quote(file["file_name"], safe=""),
                    "X-Content-Type-Options": "nosniff",
                },
            )

    return router
