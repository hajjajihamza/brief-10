from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.comptes.enums import AccountType, AccountStatus


class CompteCreate(BaseModel):
    id_user: int = Field(gt=0)
    type_compte: AccountType


class CompteUpdate(BaseModel):
    statut: AccountStatus | None = None


class CompteResponse(BaseModel):
    id: int
    numero_compte: str
    solde: Decimal
    type_compte: AccountType
    statut: AccountStatus
    date_ouverture: datetime
    id_user: int

    model_config = ConfigDict(from_attributes=True)
