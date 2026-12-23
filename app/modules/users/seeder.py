from sqlalchemy.orm import Session

from app.modules.users.models import User
from app.modules.users.enums import UserStatus
from app.modules.roles.models import Role
from app.modules.roles.enums import RoleName
from app.core.security import hash_password


def seed_users(db: Session):

    # Get roles
    admin_role = db.query(Role).filter_by(
        nom=RoleName.ADMIN
    ).first()

    gestionnaire_role = db.query(Role).filter_by(
        nom=RoleName.GESTIONNAIRE
    ).first()

    client_role = db.query(Role).filter_by(
        nom=RoleName.CLIENT
    ).first()

    # Users to seed
    users = [
        User(
            nom="Admin",
            prenom="System",
            email="admin@banking.com",
            hashed_password=hash_password("password"),
            statut=UserStatus.ACTIF,
            id_role=admin_role.id
        ),
        User(
            nom="Gestionnaire",
            prenom="Ahmed",
            email="ahmed@banking.com",
            hashed_password=hash_password("password"),
            statut=UserStatus.ACTIF,
            id_role=gestionnaire_role.id
        ),
        User(
            nom="Client",
            prenom="Mohamed",
            email="mohamed@banking.com",
            hashed_password=hash_password("password"),
            statut=UserStatus.ACTIF,
            id_role=client_role.id
        )
    ]

    # Insert users if they don't exist
    for user in users:

        existing_user = db.query(User).filter_by(
            email=user.email
        ).first()

        if not existing_user:
            db.add(user)

    db.commit()
