from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schema.pagination_schema import PaginationResponse
from app.modules.transactions.enums import TransactionType
from app.modules.transactions.schemas import (
    DepotCreate,
    RetraitCreate,
    TransactionResponse,
    VirementCreate,
)
from app.modules.transactions.service import TransactionService
from app.modules.roles.enums import RoleName
from app.modules.users.dependencies import require_role

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(require_role(RoleName.CLIENT))]
)


# ==============================
#     Dependency injection
# ==============================
def get_transaction_service(
    db: Annotated[Session, Depends(get_db)],
) -> TransactionService:
    return TransactionService(db)


# ==============================
#          Endpoints
# ==============================

@router.get(
    "/",
    response_model=PaginationResponse[TransactionResponse]
)
def all_transactions(
    service: Annotated[TransactionService, Depends(get_transaction_service)],
    type_transaction: TransactionType | None = None,
    order_by: str | None = None,
    descending: bool = False,
    skip: int = Query(default=None, ge=0),
    limit: int = Query(default=None, gt=0, le=100),
) -> PaginationResponse[TransactionResponse]:
    return service.find_all(type_transaction,order_by, descending, skip, limit)


@router.get(
    "/compte/{account_id}",
    response_model=PaginationResponse[TransactionResponse],
)
def account_history(
    service: Annotated[TransactionService, Depends(get_transaction_service)],
    account_id: int,
    order_by: str | None = None,
    descending: bool = False,
    skip: int = Query(default=None, ge=0),
    limit: int = Query(default=None, gt=0, le=100),
) -> PaginationResponse[TransactionResponse]:
    return service.account_history(account_id, order_by, descending, skip, limit)


@router.post(
    "/depots", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED
)
def create_deposit(
    data: DepotCreate,
    service: Annotated[TransactionService, Depends(get_transaction_service)],
) -> TransactionResponse:
    return service.deposit(data)


@router.post(
    "/retraits", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED
)
def create_withdrawal(
    data: RetraitCreate,
    service: Annotated[TransactionService, Depends(get_transaction_service)],
) -> TransactionResponse:
    return service.withdraw(data)


@router.post(
    "/virements", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED
)
def create_transfer(
    data: VirementCreate,
    service: Annotated[TransactionService, Depends(get_transaction_service)],
) -> TransactionResponse:
    return service.transfer(data)


@router.get("/{transaction_id}", response_model=TransactionResponse)
def show_transaction(
    transaction_id: int,
    service: Annotated[TransactionService, Depends(get_transaction_service)],
) -> TransactionResponse:
    return service.find(transaction_id)
