import pytest

from app.modules.users.models import User
from app.modules.roles.models import Role
from app.modules.users.enums import UserStatus
from app.modules.roles.enums import RoleName
from app.modules.users.service import hash_password


@pytest.fixture
def test_user(db_session):
    # Créer le rôle CLIENT
    role = Role(nom=RoleName.CLIENT)

    db_session.add(role)
    db_session.flush()

    # Créer un utilisateur de test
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


def test_login_success(client, test_user):
    response = client.post(
        "/auth/login",
        json={
            "email": "test@finbank.ma",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data