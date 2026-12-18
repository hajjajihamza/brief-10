from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.transactions.enums import TransactionType


class TransactionCreateBase(BaseModel):
    montant: Decimal = Field(gt=0, max_digits=15, decimal_places=2)
    motif: str | None = Field(default=None, max_length=255)


class DepotCreate(TransactionCreateBase):
    id_compte: int = Field(gt=0)


class RetraitCreate(TransactionCreateBase):
    id_compte: int = Field(gt=0)


class VirementCreate(TransactionCreateBase):
    id_compte_source: int = Field(gt=0)
    id_compte_destination: int = Field(gt=0)


class TransactionResponse(BaseModel):
    id: int
    montant: Decimal
    type_transaction: TransactionType
    date_transaction: datetime
    motif: str | None
    id_compte: int | None = None
    id_compte_source: int | None = None
    id_compte_destination: int | None = None

    model_config = ConfigDict(from_attributes=True)
