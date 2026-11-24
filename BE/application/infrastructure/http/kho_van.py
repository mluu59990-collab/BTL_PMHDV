"""Quyền truy cập và thực thi procedure dùng chung cho kho và kiện."""

from typing import Annotated

from fastapi import Depends, HTTPException, Path

from application.domain.ports.co_so_du_lieu import ProcedureSession
from application.infrastructure.http.phu_thuoc import get_procedures
from application.infrastructure.http.xac_thuc import current_user

ResourceID = Annotated[int, Path(gt=0, le=9223372036854775807)]


async def reader(user: Annotated[dict, Depends(current_user)]):
    if user["role"] not in ("ADMIN", "MANAGER", "SALE"):
        raise HTTPException(403, "Không có quyền xem kho/kiện hàng")
    return user


Session = Annotated[ProcedureSession, Depends(get_procedures)]
Reader = Annotated[dict, Depends(reader)]
