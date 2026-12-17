from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schema.pagination_schema import PaginationResponse

from app.modules.users.service import UserService
from app.modules.users.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
)
from app.modules.users.enums import UserStatus

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# ==============================
#     Dependency injection
# ==============================
def get_user_service(
    db: Annotated[Session, Depends(get_db)]
) -> UserService:
    return UserService(db)


# ==============================
#          Endpoints
# ==============================
@router.get(
    "/",
    response_model=PaginationResponse[UserResponse]
)
def all(
    service: Annotated[UserService, Depends(get_user_service)],
    nom: str | None = None,
    prenom: str | None = None,
    email: str | None = None,
    id_role: int | None = None,
    statut: UserStatus | None = None,
    order_by: str | None = None,
    descending: bool = False,
    skip: int | None = None,
    limit: int | None = None
) -> PaginationResponse[UserResponse]:

    return service.find_all(
        nom=nom,
        prenom=prenom,
        email=email,
        id_role=id_role,
        statut=statut,
        order_by=order_by,
        descending=descending,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def show(
    user_id: int,
    service: Annotated[UserService, Depends(get_user_service)]
) -> UserResponse:

    return service.find(user_id)


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create(
    data: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)]
) -> UserResponse:

    return service.create(data)


@router.patch(
    "/{user_id}",
    response_model=UserResponse
)
def update(
    user_id: int,
    data: UserUpdate,
    service: Annotated[UserService, Depends(get_user_service)]
) -> UserResponse:

    return service.update(user_id, data)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    user_id: int,
    service: Annotated[UserService, Depends(get_user_service)]
) -> None:

    service.delete(user_id)