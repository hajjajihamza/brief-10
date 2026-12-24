from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.modules.comptes.enums import AccountStatus, AccountType
from app.modules.transactions.exceptions import InsufficientBalanceException
from app.modules.transactions.schemas import DepotCreate, RetraitCreate, VirementCreate
from app.modules.transactions.service import TransactionService
from app.modules.roles.enums import RoleName
from app.modules.users.enums import UserStatus


# 1 - Créer un compte fictif
def make_compte(id=1, id_user=10, solde="1000"):
    return SimpleNamespace(
        id=id,
        id_user=id_user,
        solde=Decimal(solde),
        type_compte=AccountType.COURANT,
        statut=AccountStatus.ACTIF,
        user=SimpleNamespace(
            statut=UserStatus.ACTIF,
            role=SimpleNamespace(nom=RoleName.CLIENT)
        )
    )


# 2 - Préparer le service et la base de données
def make_service(accounts):
    db = MagicMock()
    db.scalars.return_value.all.return_value = accounts

    service = TransactionService(db)
    service.repository = MagicMock()
    service.repository.withdrawal_total.return_value = Decimal("0")

    return service, db


# 3 - Désactiver le vrai mapper
@pytest.fixture(autouse=True)
def mock_mapper():
    with patch("app.modules.transactions.service.TransactionMapper") as mapper:
        mapper.to_response.side_effect = lambda tx: tx
        yield mapper


# TEST 1 : Dépôt réussi
def test_deposit_success():
    compte = make_compte()
    service, db = make_service([compte])

    service.deposit(
        DepotCreate(id_compte=1, montant=Decimal("500"), motif="test")
    )

    assert compte.solde == Decimal("1500")
    db.commit.assert_called_once()


# TEST 2 : Retrait avec solde insuffisant
def test_withdraw_insufficient_balance():
    compte = make_compte(solde="100")
    service, db = make_service([compte])

    with pytest.raises(InsufficientBalanceException):
        service.withdraw(
            RetraitCreate(id_compte=1, montant=Decimal("500"), motif="test")
        )

    assert compte.solde == Decimal("100")
    db.rollback.assert_called_once()


# TEST 3 : Virement réussi
def test_transfer_success():
    source = make_compte(id=1, solde="1000")
    destination = make_compte(id=2, solde="200")

    service, db = make_service([source, destination])

    service.transfer(
        VirementCreate(
            id_compte_source=1,
            id_compte_destination=2,
            montant=Decimal("300"),
            motif="test"
        )
    )

    assert source.solde == Decimal("700")
    assert destination.solde == Decimal("500")
    db.commit.assert_called_once()