from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.roles.service import RoleService
from app.modules.roles.schemas import RoleResponse
from app.core.schema.pagination_schema import PaginationResponse
from app.modules.roles.enums import RoleName
from app.modules.users.dependencies import require_role

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/roles",
    tags=["Roles"],
    dependencies=[Depends(require_role(RoleName.ADMIN))]
)

# ==============================
#     Dependency injection
# ==============================
def get_role_service(
    db: Annotated[Session, Depends(get_db)]
) -> RoleService:
    return RoleService(db)

# ==============================
#          Endpoints
# ==============================
@router.get(
    "/",
    response_model=PaginationResponse[RoleResponse]
)
def all(
    service: Annotated[RoleService, Depends(get_role_service)],
    nom: str | None = None,
    order_by: str | None = None,
    descending: bool = False,
    skip: int | None = None,
    limit: int | None = None
) -> PaginationResponse[RoleResponse]:

    return service.find_all(
        nom=nom,
        order_by=order_by,
        descending=descending,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{role_id}",
    response_model=RoleResponse
)
def show(
    role_id: int,
    service: Annotated[RoleService, Depends(get_role_service)]
):
    return service.find(role_id)


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    role_id: int,
    service: Annotated[RoleService, Depends(get_role_service)]
):
    service.delete(role_id)