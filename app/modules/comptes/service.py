import secrets

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.modules.comptes.models import Compte
from app.modules.comptes.enums import AccountType, AccountStatus
from app.modules.comptes.schemas import (
    CompteCreate,
    CompteUpdate,
    CompteResponse
)
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.mapper import CompteMapper
from app.modules.comptes.exceptions import (
    CompteNotFoundException,
    CompteAlreadyExistsException,
    ClientNotFoundException,
    UserNotClientException,
    ClientAccountAlreadyExistsException
)

from app.modules.users.repository import UserRepository
from app.modules.users.enums import UserStatus
from app.modules.roles.enums import RoleName

from app.core.schema.pagination_schema import PaginationResponse


class CompteService:

    def __init__(self, db: Session):
        self.db = db
        self.compte_repository = CompteRepository(db)
        self.user_repository = UserRepository(db)

    # Generate account number
    def _generate_account_number(self) -> str:

        for _ in range(10):

            number = f"REF{secrets.randbelow(10**14):014d}"

            existing = self.compte_repository.find_one_by(
                numero_compte=number
            )

            if not existing:
                return number

        raise CompteAlreadyExistsException(
            "Unable to generate a unique account number"
        )

    # Find all
    def find_all(
        self,
        id_user: int | None = None,
        numero_compte: str | None = None,
        type_compte: AccountType | None = None,
        statut: AccountStatus | None = None,
        order_by: str | None = None,
        descending: bool = False,
        skip: int | None = None,
        limit: int | None = None
    ) -> PaginationResponse[CompteResponse]:

        filters = {
            "id_user": id_user,
            "numero_compte": numero_compte,
            "type_compte": type_compte,
            "statut": statut
        }

        filters = {
            key: value
            for key, value in filters.items()
            if value is not None
        }

        comptes = self.compte_repository.find_by(
            skip,
            limit,
            order_by,
            descending,
            **filters
        )

        total = self.compte_repository.count(**filters)

        return PaginationResponse[CompteResponse](
            items=[
                CompteMapper.to_response(compte)
                for compte in comptes
            ],
            total=total,
            skip=skip or 0,
            limit=limit or 10
        )

    # Find by id
    def find(self, compte_id: int) -> CompteResponse:

        compte = self.compte_repository.find(compte_id)

        if compte is None:
            raise CompteNotFoundException(
                f"Compte with id {compte_id} not found"
            )

        return CompteMapper.to_response(compte)

    # Create
    def create(self, data: CompteCreate) -> CompteResponse:

        try:
            # Check if user exists
            user = self.user_repository.find(data.id_user)

            if user is None:
                raise ClientNotFoundException(
                    f"User with id {data.id_user} not found"
                )

            # Check user role
            if user.role.nom != RoleName.CLIENT:
                raise UserNotClientException(
                    "Only clients can own bank accounts"
                )

            # Check user status
            if user.statut != UserStatus.ACTIF:
                raise UserNotClientException(
                    "Blocked users cannot create accounts"
                )

            # Check if account type already exists for this client
            existing_compte = self.compte_repository.find_one_by(
                id_user=data.id_user,
                type_compte=data.type_compte
            )

            if existing_compte:
                raise ClientAccountAlreadyExistsException(
                    f"Client already has a {data.type_compte.value} account"
                )

            # Generate account number
            numero_compte = self._generate_account_number()

            # Create account
            compte = Compte(
                numero_compte=numero_compte,
                solde=0,
                type_compte=data.type_compte,
                statut=AccountStatus.ACTIF,
                id_user=data.id_user
            )

            self.compte_repository.create(compte)
            self.db.commit()

            return CompteMapper.to_response(compte)

        except IntegrityError:
            self.db.rollback()
            raise CompteAlreadyExistsException(
                "Account already exists or account number is duplicated"
            )

        except Exception:
            self.db.rollback()
            raise

    # Update
    def update(
        self,
        compte_id: int,
        data: CompteUpdate
    ) -> CompteResponse:

        try:
            compte = self.compte_repository.find(compte_id)

            if compte is None:
                raise CompteNotFoundException(
                    f"Compte with id {compte_id} not found"
                )

            update_data = data.model_dump(
                exclude_unset=True,
                exclude_none=True
            )

            self.compte_repository.update(
                compte,
                update_data
            )

            self.db.commit()

            return CompteMapper.to_response(compte)

        except Exception:
            self.db.rollback()
            raise
