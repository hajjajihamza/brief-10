from datetime import datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.schema.pagination_schema import PaginationResponse
from app.modules.comptes.enums import AccountStatus, AccountType
from app.modules.comptes.models import Compte
from app.modules.roles.enums import RoleName
from app.modules.transactions.enums import TransactionType
from app.modules.transactions.exceptions import (
    InsufficientBalanceException,
    TransactionNotFoundException,
    TransactionRejectedException,
)
from app.modules.transactions.mapper import TransactionMapper
from app.modules.transactions.models import Depot, Retrait, Transaction, Virement
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepotCreate,
    RetraitCreate,
    TransactionResponse,
    VirementCreate,
)
from app.modules.users.enums import UserStatus
from app.modules.comptes.exceptions import CompteNotFoundException


class TransactionService:
    WITHDRAWAL_LIMITS = {
        AccountType.COURANT: (Decimal("2000.00"), Decimal("5000.00")),
        AccountType.EPARGNE: (Decimal("500.00"), Decimal("1000.00")),
    }

    def __init__(self, db: Session):
        self.db = db
        self.repository = TransactionRepository(db)

    def find_all(
        self,
        type_transaction: TransactionType | None,
        order_by: str | None,
        descending: bool,
        skip: int | None,
        limit: int | None
    ) -> PaginationResponse[TransactionResponse]:
        filters = (
            {"type_transaction": type_transaction}
            if type_transaction is not None
            else {}
        )

        transactions = self.repository.find_by(
            skip=skip,
            limit=limit,
            order_by=order_by,
            descending=descending,
            **filters,
        )

        return PaginationResponse[TransactionResponse](
            items=[TransactionMapper.to_response(item) for item in transactions],
            total=self.repository.count(**filters),
            skip=skip or 0,
            limit=limit or 10,
        )

    def find(self, transaction_id: int) -> TransactionResponse:
        transaction = self.repository.find(transaction_id)
        if transaction is None:
            raise TransactionNotFoundException(f"Transaction {transaction_id} not found")
        return TransactionMapper.to_response(transaction)

    def account_history(
        self,
        account_id: int,
        order_by: str | None,
        descending: bool,
        skip: int| None,
        limit: int | None
    ) -> PaginationResponse[TransactionResponse]:
        transactions = self.repository.find_by_account(account_id,order_by, descending, skip, limit)

        return PaginationResponse[TransactionResponse](
            items=[TransactionMapper.to_response(item) for item in transactions],
            total=self.repository.count_by_account(account_id),
            skip=skip or 0,
            limit=limit or 10
        )

    def deposit(self, data: DepotCreate) -> TransactionResponse:
        try:
            self._validate_amount(data.montant)
            account = self._lock_accounts([data.id_compte])[data.id_compte]
            self._ensure_active_client_account(account)
            account.solde += data.montant
            transaction = Depot(
                montant=data.montant,
                type_transaction=TransactionType.DEPOT,
                motif=data.motif,
                id_compte=account.id,
            )
            return self._persist(transaction)
        except Exception:
            self.db.rollback()
            raise

    def withdraw(self, data: RetraitCreate) -> TransactionResponse:
        try:
            self._validate_amount(data.montant)
            account = self._lock_accounts([data.id_compte])[data.id_compte]
            self._ensure_active_client_account(account)
            if account.solde < data.montant:
                raise InsufficientBalanceException()

            per_withdrawal_limit, daily_limit = self.WITHDRAWAL_LIMITS[
                account.type_compte
            ]
            if data.montant > per_withdrawal_limit:
                raise TransactionRejectedException(
                    f"Withdrawal exceeds the {per_withdrawal_limit} MAD per-withdrawal limit"
                )

            now = datetime.now(timezone.utc)
            start = datetime.combine(now.date(), time.min, tzinfo=timezone.utc)
            total_today = self.repository.withdrawal_total(
                account.id, start, start + timedelta(days=1)
            )
            if total_today + data.montant > daily_limit:
                raise TransactionRejectedException(
                    f"Withdrawal exceeds the {daily_limit} MAD daily limit"
                )

            account.solde -= data.montant
            transaction = Retrait(
                montant=data.montant,
                type_transaction=TransactionType.RETRAIT,
                motif=data.motif,
                id_compte=account.id,
            )
            return self._persist(transaction)
        except Exception:
            self.db.rollback()
            raise

    def transfer(self, data: VirementCreate) -> TransactionResponse:
        try:
            self._validate_amount(data.montant)
            if data.id_compte_source == data.id_compte_destination:
                raise TransactionRejectedException(
                    "Source and destination accounts must differ"
                )

            accounts = self._lock_accounts([data.id_compte_source, data.id_compte_destination])
            source = accounts[data.id_compte_source]
            destination = accounts[data.id_compte_destination]
            self._ensure_active_client_account(source)
            self._ensure_active_client_account(destination)

            if source.id_user != destination.id_user:
                raise TransactionRejectedException(
                    "Transfers are allowed only between accounts belonging to the same client"
                )
            if source.solde < data.montant:
                raise InsufficientBalanceException()

            source.solde -= data.montant
            destination.solde += data.montant
            transaction = Virement(
                montant=data.montant,
                type_transaction=TransactionType.VIREMENT,
                motif=data.motif,
                id_compte_source=source.id,
                id_compte_destination=destination.id,
            )
            return self._persist(transaction)
        except Exception:
            self.db.rollback()
            raise

    def _persist(self, transaction: Transaction) -> TransactionResponse:
        self.db.add(transaction)
        self.db.flush()
        response = TransactionMapper.to_response(transaction)
        self.db.commit()
        return response

    @staticmethod
    def _validate_amount(amount: Decimal) -> None:
        if amount <= 0:
            raise TransactionRejectedException("Transaction amount must be greater than zero")

    def _lock_accounts(self, account_ids: list[int]) -> dict[int, Compte]:
        # Lock in a stable order to reduce deadlocks when concurrent transfers
        # touch the same pair of accounts in opposite directions.
        rows = self.db.scalars(
            select(Compte)
            .where(Compte.id.in_(account_ids))
            .order_by(Compte.id)
            .with_for_update()
        ).all()
        accounts = {row.id: row for row in rows}
        for account_id in account_ids:
            if account_id not in accounts:
                raise CompteNotFoundException(f"Account {account_id} not found")
        return accounts

    @staticmethod
    def _ensure_active_client_account(account: Compte) -> None:
        if account.statut != AccountStatus.ACTIF:
            raise TransactionRejectedException(
                "Blocked accounts cannot send or receive transactions"
            )
        user = account.user
        if user.statut != UserStatus.ACTIF:
            raise TransactionRejectedException("Blocked clients cannot perform transactions")
        if user.role.nom != RoleName.CLIENT:
            raise TransactionRejectedException("Transactions are allowed only for client accounts")