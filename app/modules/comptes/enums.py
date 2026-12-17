from enum import Enum


class AccountType(str, Enum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


class AccountStatus(str, Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"
