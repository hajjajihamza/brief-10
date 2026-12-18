from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.affectations.exceptions import (
    AffectationConflictException,
    AffectationNotFoundException,
    AffectationRejectedException,
)
from app.modules.affectations.models import Affectation
from app.modules.affectations.repository import AffectationRepository
from app.modules.affectations.schemas import AffectationCreate, AffectationResponse
from app.modules.roles.enums import RoleName
from app.modules.users.repository import UserRepository


class AffectationService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = AffectationRepository(db)
        self.user_repository = UserRepository(db)

    def create(self, data: AffectationCreate) -> AffectationResponse:
        try:
            if data.id_gestionnaire == data.id_client:
                raise AffectationRejectedException("Manager and client must be different users")

            gestionnaire = self.user_repository.find(data.id_gestionnaire)
            client = self.user_repository.find(data.id_client)
            if gestionnaire is None:
                raise AffectationRejectedException(f"Manager {data.id_gestionnaire} not found")
            if client is None:
                raise AffectationRejectedException(f"Client {data.id_client} not found")
            if gestionnaire.role.nom != RoleName.GESTIONNAIRE:
                raise AffectationRejectedException("The selected user is not a manager")
            if client.role.nom != RoleName.CLIENT:
                raise AffectationRejectedException("The selected user is not a client")

            existing = self.repository.find_one_by(
                id_gestionnaire=data.id_gestionnaire,
                id_client=data.id_client,
            )
            if existing is not None:
                raise AffectationConflictException()

            affectation = Affectation(
                id_gestionnaire=data.id_gestionnaire,
                id_client=data.id_client,
            )
            self.repository.create(affectation)
            self.db.commit()
            return AffectationResponse.model_validate(affectation)
        except IntegrityError as error:
            self.db.rollback()
            raise AffectationConflictException() from error
        except Exception:
            self.db.rollback()
            raise

    def delete(self, affectation_id: int) -> None:
        try:
            affectation = self.repository.find(affectation_id)
            if affectation is None:
                raise AffectationNotFoundException(
                    f"Affectation {affectation_id} not found"
                )
            self.repository.delete(affectation)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
