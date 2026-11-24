"""Dependencies HTTP cho các phân hệ CMS mở rộng."""

from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from application.domain.ports.luu_ho_so import CmsStore
from application.infrastructure.db.luu_ho_so import MySQLCmsStore
from application.infrastructure.db.phien_ket_noi import get_session
from application.infrastructure.http.xac_thuc import require_roles


async def get_cms_store(session: AsyncSession = Depends(get_session)) -> CmsStore:
    return MySQLCmsStore(session)


Store = Annotated[CmsStore, Depends(get_cms_store)]
Admin = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER"))]
Commercial = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER", "SALE"))]
OrderOperator = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER", "SALE"))]
OrderViewer = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER", "SALE"))]
Documents = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER", "SALE"))]
Finance = Annotated[dict, Depends(require_roles("ADMIN", "MANAGER"))]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]
Search = Annotated[str | None, Query(max_length=150)]
