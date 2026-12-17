from app.core.exceptions import AppException


class UserNotFoundException(AppException):

    def __init__(self, message: str = "User not found"):
        super().__init__(message, 404)


class UserAlreadyExistsException(AppException):

    def __init__(self, message: str = "User already exists"):
        super().__init__(message, 409)
