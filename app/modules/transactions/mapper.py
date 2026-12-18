from app.modules.transactions.models import Depot, Retrait, Transaction, Virement
from app.modules.transactions.schemas import TransactionResponse


class TransactionMapper:
    @staticmethod
    def to_response(transaction: Transaction) -> TransactionResponse:
        fields: dict[str, int] = {}
        if isinstance(transaction, (Depot, Retrait)):
            fields["id_compte"] = transaction.id_compte
        elif isinstance(transaction, Virement):
            fields["id_compte_source"] = transaction.id_compte_source
            fields["id_compte_destination"] = transaction.id_compte_destination

        return TransactionResponse(
            id=transaction.id,
            montant=transaction.montant,
            type_transaction=transaction.type_transaction,
            date_transaction=transaction.date_transaction,
            motif=transaction.motif,
            **fields,
        )
