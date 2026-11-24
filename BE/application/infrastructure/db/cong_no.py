"""Adapter truy vấn cho sổ công nợ, dùng cùng session với hồ sơ và vận chuyển."""

from sqlalchemy.exc import DBAPIError

from application.domain.ngoai_le import UseCaseError
from application.infrastructure.db.luu_ho_so import MySQLCmsStore, _rows


class ReceivableStore(MySQLCmsStore):
    async def execute(self, statement, **params):
        try:
            return await self._execute(statement, **params)
        except DBAPIError as exc:
            if exc.orig.args[0] in (1205, 1213):
                raise UseCaseError(
                    409, "Dữ liệu đang được xử lý đồng thời. Gửi lại cùng idempotency_key."
                ) from exc
            raise

    async def rows(self, statement, **params):
        return _rows(await self.execute(statement, **params))

    async def one(self, statement, **params):
        return next(iter(await self.rows(statement, **params)), None)

    async def scalar(self, statement, **params):
        return (await self.execute(statement, **params)).scalar_one()
