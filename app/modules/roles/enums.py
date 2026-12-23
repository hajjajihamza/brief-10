from enum import Enum


class RoleName(str, Enum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"
    AUTH = 'AUTH'