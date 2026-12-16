from app.modules.roles.models import Role
from app.modules.users.models import User

from app.core.database import SessionLocal
from app.core.seeder.database_seeder import seed_database


def run():

    db = SessionLocal()

    try:
        seed_database(db)
        print("Database seeded successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    run()