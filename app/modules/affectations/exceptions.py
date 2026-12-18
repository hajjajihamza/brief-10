from app.core.exceptions import AppException


class AffectationNotFoundException(AppException):
    def __init__(self, message: str = "Affectation not found"):
        super().__init__(message, 404)


class AffectationConflictException(AppException):
    def __init__(self, message: str = "This client is already assigned to this manager"):
        super().__init__(message, 409)


class AffectationRejectedException(AppException):
    def __init__(self, message: str):
        super().__init__(message, 400)
