
from sqlalchemy.orm import Session

from app.core.abstract.base_repository import BaseRepository
from app.modules.roles.models import Role


class RoleRepository(BaseRepository[Role]):

    def __init__(self, db: Session):
        super().__init__(db)

    @property
    def model(self) -> type[Role]:
        return Role