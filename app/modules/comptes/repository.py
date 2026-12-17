from sqlalchemy.orm import Session

from app.core.abstract.base_repository import BaseRepository
from app.modules.comptes.models import Compte


class CompteRepository(BaseRepository[Compte]):

    def __init__(self, db: Session):
        super().__init__(db)

    @property
    def model(self) -> type[Compte]:
        return Compte
