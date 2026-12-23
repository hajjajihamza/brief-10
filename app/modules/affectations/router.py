from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.affectations.schemas import AffectationCreate, AffectationResponse
from app.modules.affectations.service import AffectationService
from app.modules.roles.enums import RoleName
from app.modules.users.dependencies import require_role

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/affectations",
    tags=["Affectations"],
    dependencies=[Depends(require_role(RoleName.ADMIN))]
)

# ==============================
#     Dependency injection
# ==============================
def get_affectation_service(
    db: Annotated[Session, Depends(get_db)],
) -> AffectationService:
    return AffectationService(db)


# ==============================
#          Endpoints
# ==============================

@router.post(
    "/",
    response_model=AffectationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create(
    data: AffectationCreate,
    service: Annotated[AffectationService, Depends(get_affectation_service)],
) -> AffectationResponse:
    return service.create(data)


@router.delete("/{affectation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    affectation_id: int,
    service: Annotated[AffectationService, Depends(get_affectation_service)],
) -> None:
    service.delete(affectation_id)
