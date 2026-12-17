from app.modules.comptes.models import Compte
from app.modules.comptes.schemas import CompteResponse


class CompteMapper:

    @staticmethod
    def to_response(compte: Compte) -> CompteResponse:
        return CompteResponse.model_validate(compte)
