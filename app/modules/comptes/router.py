from typing import Annotated

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schema.pagination_schema import PaginationResponse

from app.modules.comptes.service import CompteService
from app.modules.comptes.schemas import (
    CompteCreate,
    CompteUpdate,
    CompteResponse
)
from app.modules.comptes.enums import AccountType, AccountStatus
from app.modules.roles.enums import RoleName
from app.modules.users.dependencies import require_role

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/comptes",
    tags=["Comptes"],
    dependencies=[Depends(require_role(RoleName.GESTIONNAIRE))]
)


# ==============================
#     Dependency injection
# ==============================
def get_compte_service(
    db: Annotated[Session, Depends(get_db)]
) -> CompteService:
    return CompteService(db)


# ==============================
#          Endpoints
# ==============================

# Find all
@router.get(
    "/",
    response_model=PaginationResponse[CompteResponse]
)
def all(
    service: Annotated[CompteService, Depends(get_compte_service)],
    id_user: int | None = None,
    numero_compte: str | None = None,
    type_compte: AccountType | None = None,
    statut: AccountStatus | None = None,
    order_by: str | None = None,
    descending: bool = False,
    skip: int = Query(default=None, ge=0),
    limit: int = Query(default=None, gt=0)
) -> PaginationResponse[CompteResponse]:

    return service.find_all(
        id_user=id_user,
        numero_compte=numero_compte,
        type_compte=type_compte,
        statut=statut,
        order_by=order_by,
        descending=descending,
        skip=skip,
        limit=limit
    )


# Find by id
@router.get(
    "/{compte_id}",
    response_model=CompteResponse
)
def show(
    compte_id: int,
    service: Annotated[CompteService, Depends(get_compte_service)]
) -> CompteResponse:

    return service.find(compte_id)


# Create
@router.post(
    "/",
    response_model=CompteResponse,
    status_code=status.HTTP_201_CREATED
)
def create(
    data: CompteCreate,
    service: Annotated[CompteService, Depends(get_compte_service)]
) -> CompteResponse:

    return service.create(data)


# Update
@router.patch(
    "/{compte_id}",
    response_model=CompteResponse
)
def update(
    compte_id: int,
    data: CompteUpdate,
    service: Annotated[CompteService, Depends(get_compte_service)]
) -> CompteResponse:

    return service.update(compte_id, data)
