from sqlalchemy.orm import Session

from app.modules.roles.seeder import seed_roles


def seed_database(db: Session):

    seed_roles(db)