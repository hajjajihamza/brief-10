from sqlalchemy.orm import Session

from app.modules.roles.schemas import RoleResponse
from app.modules.roles.repository import RoleRepository
from app.modules.roles.mapper import RoleMapper

from app.modules.roles.exceptions import (
    RoleNotFoundException,
)
from app.core.schema.pagination_schema import PaginationResponse

class RoleService:

    def __init__(self, db: Session):
        self.db = db
        self.role_repository = RoleRepository(db)

    # Find all
    def find_all(
        self,
        nom: str | None = None,
        order_by: str | None = None,
        descending: bool = False,
        skip: int | None = None,
        limit: int | None = None
    ) -> PaginationResponse[RoleResponse]:

        return PaginationResponse[RoleResponse](
            items=[
                RoleMapper.to_response(role)
                for role in self.role_repository.find_by(skip, limit, order_by, descending, nom=nom)
            ],
            total=self.role_repository.count(nom=nom),
            skip=skip or 0,
            limit=limit or 10
        )

    # Find by id
    def find(self, role_id: int) -> RoleResponse:
        role = self.role_repository.find(role_id)

        if role is None:
            raise RoleNotFoundException(f"Role with id {role_id}, not found")

        return RoleMapper.to_response(role)

    # Delete
    def delete(self, role_id: int) -> None:
        try:
            role = self.role_repository.find(role_id)

            if role is None:
                raise RoleNotFoundException(f"Role with id {role_id}, not found")

            self.role_repository.delete(role)
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise
