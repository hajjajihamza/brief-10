from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.comptes.models import Compte
from app.modules.transactions.enums import TransactionType


class Transaction(Base):
    __tablename__ = "transactions"

    __table_args__ = (
        CheckConstraint("montant > 0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    montant: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False,
    )

    type_transaction: Mapped[TransactionType] = mapped_column(
        SQLAlchemyEnum(TransactionType),
        nullable=False,
    )

    date_transaction: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(),
    )

    motif: Mapped[str | None] = mapped_column(String(255), nullable=True)

    __mapper_args__ = {
        "polymorphic_on": type_transaction,
        # Transaction is the shared table in the hierarchy.Persisted rows
        # doivent utiliser l'une des identités des sous-types concrets indiqués ci-dessous.
        "polymorphic_abstract": True,
    }


class Depot(Transaction):
    __tablename__ = "depots"

    id: Mapped[int] = mapped_column(
        ForeignKey(
            "transactions.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    id_compte: Mapped[int] = mapped_column(
        ForeignKey(
            "comptes.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    compte: Mapped["Compte"] = relationship()

    __mapper_args__ = {"polymorphic_identity": TransactionType.DEPOT}


class Retrait(Transaction):
    __tablename__ = "retraits"

    id: Mapped[int] = mapped_column(
        ForeignKey(
            "transactions.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )
    id_compte: Mapped[int] = mapped_column(
        ForeignKey(
            "comptes.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    compte: Mapped["Compte"] = relationship()

    __mapper_args__ = {"polymorphic_identity": TransactionType.RETRAIT}


class Virement(Transaction):
    __tablename__ = "virements"

    __table_args__ = (
        CheckConstraint("id_compte_source <> id_compte_destination"),
    )

    id: Mapped[int] = mapped_column(
        ForeignKey(
            "transactions.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    id_compte_source: Mapped[int] = mapped_column(
        ForeignKey(
            "comptes.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    id_compte_destination: Mapped[int] = mapped_column(
        ForeignKey(
            "comptes.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    compte_source: Mapped["Compte"] = relationship(
        foreign_keys=[id_compte_source],
    )

    compte_destination: Mapped["Compte"] = relationship(
        foreign_keys=[id_compte_destination],
    )

    __mapper_args__ = {"polymorphic_identity": TransactionType.VIREMENT}
