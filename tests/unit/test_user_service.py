
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService


# 1 - Créer un faux utilisateur
def make_user():
    return SimpleNamespace(
        id=1,
        nom="Test",
        prenom="User",
        email="a@finbank.ma",
        hashed_password="hashed",
        statut="ACTIF",
        id_role=1,
        role=SimpleNamespace(nom="CLIENT")
    )


# 2 - Préparer le service
def make_service():
    db = MagicMock()
    service = UserService(db)

    service.user_repository = MagicMock()
    service.role_repository = MagicMock()

    return service, db


# 3 - Désactiver le vrai mapper
@pytest.fixture(autouse=True)
def mock_mapper():
    with patch("app.modules.users.service.UserMapper") as mapper:
        mapper.to_response.side_effect = lambda user: user
        yield mapper


# TEST 1 : Création d'un utilisateur
@patch("app.modules.users.service.hash_password", return_value="hashed")
def test_create_success(mock_hash):
    service, db = make_service()

    service.user_repository.find_one_by.return_value = None
    service.role_repository.find.return_value = make_user().role

    data = UserCreate(
        nom="Test",
        prenom="User",
        email="a@finbank.ma",
        password="password123",
        id_role=1
    )

    service.create(data)

    created_user = service.user_repository.create.call_args[0][0]

    assert created_user.hashed_password == "hashed"
    assert created_user.email == "a@finbank.ma"
    db.commit.assert_called_once()


# TEST 2 : Connexion réussie
@patch("app.modules.users.service.create_refresh_token", return_value="refresh-token")
@patch("app.modules.users.service.create_access_token", return_value="access-token")
@patch("app.modules.users.service.verify_password", return_value=True)
def test_login_success(mock_verify, mock_access, mock_refresh):
    service, db = make_service()

    service.user_repository.find_one_by.return_value = make_user()

    tokens = service.login("a@finbank.ma", "password123")

    assert tokens == {
        "access_token": "access-token",
        "refresh_token": "refresh-token"
    }


# TEST 3 : Renouvellement du token
@patch("app.modules.users.service.create_access_token", return_value="access-token")
@patch("app.modules.users.service.decode_token",
       return_value={"sub": "1", "type": "refresh"})
def test_refresh_success(mock_decode, mock_access):
    service, db = make_service()

    service.user_repository.find.return_value = make_user()

    result = service.refresh("refresh-token")

    assert result == {"access_token": "access-token"}
    mock_decode.assert_called_once_with("refresh-token", "refresh")