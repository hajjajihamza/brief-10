
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db

from app.modules.users.enums import UserStatus
from app.modules.roles.enums import RoleName
from app.modules.users.service import hash_password

# Importer les modèles pour enregistrer leurs tables
from app.modules.users.models import User
from app.modules.roles.models import Role


# SQLite en mémoire
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Fixture : préparer la base de données
@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


# Fixture : remplacer get_db
@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    role = Role(nom=RoleName.CLIENT)

    db_session.add(role)
    db_session.flush()

    user = User(
        nom="Test",
        prenom="User",
        email="test@finbank.ma",
        hashed_password=hash_password("password123"),
        statut=UserStatus.ACTIF,
        id_role=role.id,
    )

    db_session.add(user)
    db_session.commit()

    return user