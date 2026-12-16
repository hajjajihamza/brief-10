from sqlalchemy.orm import Session

from app.modules.roles.models import Role
from app.modules.roles.enums import RoleName


def seed_roles(db: Session):

    roles = [
        Role(nom=RoleName.ADMIN),
        Role(nom=RoleName.GESTIONNAIRE),
        Role(nom=RoleName.CLIENT),
    ]

    for role in roles:
        existing_role = db.query(Role).filter_by(
            nom=role.nom
        ).first()

        if not existing_role:
            db.add(role)

    db.commit()