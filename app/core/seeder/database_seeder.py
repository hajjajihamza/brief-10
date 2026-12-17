from sqlalchemy.orm import Session

from app.modules.roles.seeder import seed_roles
from app.modules.users.seeder import seed_users
from app.modules.comptes.seeder import seed_comptes

def seed_database(db: Session):
    seed_roles(db)
    seed_users(db)
    seed_comptes(db)