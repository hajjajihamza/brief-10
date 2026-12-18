from sqlalchemy.orm import Session

from app.core.abstract.base_repository import BaseRepository
from app.modules.affectations.models import Affectation


class AffectationRepository(BaseRepository[Affectation]):
    def __init__(self, db: Session):
        super().__init__(db)

    @property
    def model(self) -> type[Affectation]:
        return Affectation
