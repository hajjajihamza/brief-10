
from datetime import datetime

from sqlalchemy import select, func

from app.core.abstract.base_repository import BaseRepository
from app.modules.transactions.models import (
    Transaction,
    Depot,
    Retrait,
    Virement,
)


class TransactionRepository(BaseRepository[Transaction]):

    @property
    def model(self) -> type[Transaction]:
        return Transaction

    def find_by_account(
        self,
        id_compte: int,
        order_by: str | None = None,
        descending: bool | None = False,
        skip: int | None = None,
        limit: int | None = None,
    ) -> list[Transaction]:

        statement = (
            select(Transaction)
            .outerjoin(Depot, Transaction.id == Depot.id)
            .outerjoin(Retrait, Transaction.id == Retrait.id)
            .outerjoin(Virement, Transaction.id == Virement.id)
            .where(
                (Depot.id_compte == id_compte)
                | (Retrait.id_compte == id_compte)
                | (Virement.id_compte_source == id_compte)
                | (Virement.id_compte_destination == id_compte)
            )
        )

        # Order by
        if order_by and hasattr(self.model, order_by):
            column = getattr(self.model, order_by)

            if descending:
                statement = statement.order_by(column.desc())
            else:
                statement = statement.order_by(column.asc())

        # Pagination
        if skip is not None and limit is not None:
            statement = statement.offset(skip).limit(limit)

        return list(self.db.scalars(statement).unique().all())

    def count_by_account(self, id_compte: int) -> int:
        statement = (
            select(func.count(Transaction.id))
            .outerjoin(Depot, Transaction.id == Depot.id)
            .outerjoin(Retrait, Transaction.id == Retrait.id)
            .outerjoin(Virement, Transaction.id == Virement.id)
            .where(
                (Depot.id_compte == id_compte)
                | (Retrait.id_compte == id_compte)
                | (Virement.id_compte_source == id_compte)
                | (Virement.id_compte_destination == id_compte)
            )
        )

        return self.db.scalar(statement) or 0

    def withdrawal_total(
        self, id_compte: int, start: datetime, end: datetime
    ):
        statement = (
            select(func.coalesce(func.sum(Transaction.montant), 0))
            .join(Retrait, Transaction.id == Retrait.id)
            .where(
                Retrait.id_compte == id_compte,
                Transaction.date_transaction >= start,
                Transaction.date_transaction < end,
            )
        )
        return self.db.scalar(statement)
