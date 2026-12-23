from sqlalchemy.orm import Session

from app.modules.users.models import User
from app.modules.users.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
)
from app.modules.users.repository import UserRepository
from app.modules.users.mapper import UserMapper
from app.modules.users.exceptions import (
    UserNotFoundException,
    UserAlreadyExistsException,
)

from app.modules.roles.repository import RoleRepository
from app.core.schema.pagination_schema import PaginationResponse
from app.modules.users.enums import UserStatus
from app.modules.roles.exceptions import RoleNotFoundException
from app.core.security import hash_password, verify_password, create_access_token
from app.modules.users.exceptions import InvalidCredentialsException, UserBlockedException
from app.core.exceptions import InvalidTokenException
from app.core.security import create_refresh_token, decode_token


class UserService:

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)
        self.role_repository = RoleRepository(db)


    # Find all
    def find_all(
            self,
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

        filters = {
            "nom": nom,
            "prenom": prenom,
            "email": email,
            "id_role": id_role,
            "statut": statut
        }

        return PaginationResponse[UserResponse](
            items=[
                UserMapper.to_response(user)
                for user in self.user_repository.find_by(skip, limit, order_by, descending, **filters)
            ],
            total=self.user_repository.count(),
            skip=skip or 0,
            limit=limit or 10
        )


    # Find by id
    def find(self, user_id: int) -> UserResponse:
        user = self.user_repository.find(user_id)

        if user is None:
            raise UserNotFoundException(f"User with id {user_id} not found")

        return UserMapper.to_response(user)

    # Create
    def create(self, data: UserCreate) -> UserResponse:
        try:
            # Check if email already exists
            existing_user = self.user_repository.find_one_by(
                email=str(data.email)
            )

            if existing_user:
                raise UserAlreadyExistsException(
                    "Email already exists"
                )

            # Check if role exists
            role = self.role_repository.find(data.id_role)

            if role is None:
                raise RoleNotFoundException(f"Role with id {data.id_role}, not found")

            # Create user
            user = User(
                nom=data.nom,
                prenom=data.prenom,
                email=str(data.email),
                hashed_password=hash_password(data.password),
                id_role=data.id_role,
            )

            self.user_repository.create(user)
            self.db.commit()

            return UserMapper.to_response(user)

        except Exception:
            self.db.rollback()
            raise

    # UPDATE
    def update(
        self,
        user_id: int,
        data: UserUpdate
    ) -> UserResponse:

        try:
            user = self.user_repository.find(user_id)

            if user is None:
                raise UserNotFoundException("User not found")

            update_data = data.model_dump(exclude_unset=True)

            # Check email uniqueness
            if "email" in update_data and update_data["email"] is not None:

                existing_users = self.user_repository.find_one_by(
                    email=str(update_data["email"])
                )

                if existing_users and existing_users.id != user_id:
                    raise UserAlreadyExistsException(
                        "Email already exists"
                    )

                update_data["email"] = str(update_data["email"])

            self.user_repository.update(user, update_data)
            self.db.commit()

            return UserMapper.to_response(user)

        except Exception:
            self.db.rollback()
            raise

    # Delete
    def delete(self, user_id: int) -> None:

        try:
            user = self.user_repository.find(user_id)

            if user is None:
                raise UserNotFoundException(f"User with id {user_id} not found")

            self.user_repository.delete(user)
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

    def login(self, email: str, password: str) -> dict:
        user = self.user_repository.find_one_by(email = email)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsException()  # 401
        if user.statut == "BLOQUE":
            raise UserBlockedException()  # 403
        return {
            "access_token": create_access_token(user.id, user.role.nom),
            "refresh_token": create_refresh_token(user.id, user.role.nom)
        }

    def refresh(self, refresh_token: str) -> dict:
        payload = decode_token(refresh_token, "refresh")
        user = self.user_repository.find(int(payload["sub"]))
        if not user:
            raise InvalidTokenException()
        if user.statut == "BLOQUE":
            raise UserBlockedException()
        return {"access_token": create_access_token(user.id, user.role.nom)}