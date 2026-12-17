from app.core.exceptions import AppException


class CompteNotFoundException(AppException):
    def __init__(self, message: str = "Compte not found"):
        super().__init__(message, 404)


class CompteAlreadyExistsException(AppException):
    def __init__(self, message: str = "Compte already exists"):
        super().__init__(message, 409)


class ClientNotFoundException(AppException):
    def __init__(self, message: str = "Client not found"):
        super().__init__(message, 404)


class UserNotClientException(AppException):
    def __init__(self, message: str = "User is not a client"):
        super().__init__(message, 400)


class ClientAccountAlreadyExistsException(AppException):
    def __init__(self, message: str = "Client already has an account of this type"):
        super().__init__(message, 409)