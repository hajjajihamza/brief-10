
from sqlalchemy.orm import Session

from app.core.abstract.base_repository import BaseRepository
from app.modules.users.models import User


class UserRepository(BaseRepository[User]):

    def __init__(self, db: Session):
        super().__init__(db)

    @property
    def model(self) -> type[User]:
        return User