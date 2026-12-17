from sqlalchemy.orm import Session

from app.modules.comptes.models import Compte
from app.modules.comptes.enums import AccountType, AccountStatus
from app.modules.users.models import User


def seed_comptes(db: Session):

    # Get client
    client = db.query(User).filter_by(
        email="mohamed@banking.com"
    ).first()

    if client is None:
        print("Client not found. Please seed users first.")
        return

    comptes = [
        {
            "numero_compte": "MA00000000000001",
            "type_compte": AccountType.COURANT
        },
        {
            "numero_compte": "MA00000000000002",
            "type_compte": AccountType.EPARGNE
        }
    ]

    for data in comptes:

        existing_compte = db.query(Compte).filter_by(
            id_user=client.id,
            type_compte=data["type_compte"]
        ).first()

        if not existing_compte:

            compte = Compte(
                numero_compte=data["numero_compte"],
                solde=0,
                type_compte=data["type_compte"],
                statut=AccountStatus.ACTIF,
                id_user=client.id
            )

            db.add(compte)

    db.commit()
