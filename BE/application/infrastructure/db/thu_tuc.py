"""Adapter SQLAlchemy cho hợp đồng ProcedureSession."""

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from application.domain.ngoai_le import ProcedureError, ProcedureIntegrityError


class MySQLProcedures:
    def __init__(self, session: AsyncSession):
        self.session = session

    def receivables(self, actor):
        from application.application.use_cases.finance.cong_no import Receivables
        from application.infrastructure.db.cong_no import ReceivableStore

        return Receivables(ReceivableStore(self.session), actor)

    async def call(self, statement: str, params: dict | None = None):
        try:
            return await self.session.execute(text(statement), params)
        except IntegrityError as exc:
            raise ProcedureIntegrityError(exc.orig.args) from exc
        except DBAPIError as exc:
            raise ProcedureError(exc.orig.args) from exc

    async def commit(self) -> None:
        try:
            await self.session.commit()
        except IntegrityError as exc:
            raise ProcedureIntegrityError(exc.orig.args) from exc
        except DBAPIError as exc:
            raise ProcedureError(exc.orig.args) from exc

    async def rollback(self) -> None:
        await self.session.rollback()
