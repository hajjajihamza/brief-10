from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    ForeignKey,
    Numeric,
    DateTime,
    Enum as SQLAlchemyEnum,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.comptes.enums import AccountType, AccountStatus


class Compte(Base):

    __tablename__ = "comptes"

    __table_args__ = (
        UniqueConstraint(
            "id_user",
            "type_compte",
            name="uq_compte_user_type"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    numero_compte: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False,
        index=True
    )

    solde: Mapped[Decimal] = mapped_column(
        Numeric(15, 2),
        nullable=False,
        default=Decimal("0.00")
    )

    type_compte: Mapped[AccountType] = mapped_column(
        SQLAlchemyEnum(AccountType, name="type_compte"),
        nullable=False
    )

    statut: Mapped[AccountStatus] = mapped_column(
        SQLAlchemyEnum(AccountStatus, name="statut"),
        nullable=False,
        default=AccountStatus.ACTIF
    )

    date_ouverture: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now()
    )

    id_user: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    user = relationship("User", backref="comptes")
