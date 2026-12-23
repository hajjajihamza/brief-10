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
from app.modules.users.dependencies import get_current_user
from app.modules.users.mapper import UserMapper
from app.modules.users.schemas import TokenResponse, LoginRequest
from app.modules.users.schemas import RefreshRequest, AccessTokenResponse
from app.modules.roles.enums import RoleName
from app.modules.users.dependencies import require_role

# ==============================
#          Router
# ==============================
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

auth_router = APIRouter(prefix="/auth", tags=["Auth"])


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
    response_model=PaginationResponse[UserResponse],
    dependencies=[Depends(require_role(RoleName.ADMIN))]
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
    response_model=UserResponse,
    dependencies=[Depends(require_role(RoleName.AUTH))]
)
def show(
    service: Annotated[UserService, Depends(get_user_service)],
    user_id: int
) -> UserResponse:

    return service.find(user_id)


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(RoleName.ADMIN))]
)
def create(
    data: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)]
) -> UserResponse:

    return service.create(data)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(require_role(RoleName.ADMIN))]
)
def update(
    user_id: int,
    data: UserUpdate,
    service: Annotated[UserService, Depends(get_user_service)]
) -> UserResponse:

    return service.update(user_id, data)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(RoleName.ADMIN))]
)
def delete(
    user_id: int,
    service: Annotated[UserService, Depends(get_user_service)]
) -> None:

    service.delete(user_id)

@auth_router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, service=Depends(get_user_service)):
    return service.login(data.email, data.password)

@auth_router.post("/refresh", response_model=AccessTokenResponse)
def refresh(data: RefreshRequest, service=Depends(get_user_service)):
    return service.refresh(data.refresh_token)

@auth_router.get("/me", response_model=UserResponse, dependencies=[Depends(require_role(RoleName.AUTH))])
def me(user=Depends(get_current_user)):
    return UserMapper.to_response(user)