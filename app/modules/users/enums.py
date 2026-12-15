from enum import Enum


class UserStatus(str, Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"