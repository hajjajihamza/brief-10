from app.core.exceptions import AppException


class UserNotFoundException(AppException):

    def __init__(self, message: str = "User not found"):
        super().__init__(message, 404)


class UserAlreadyExistsException(AppException):

    def __init__(self, message: str = "User already exists"):
        super().__init__(message, 409)


class InvalidCredentialsException(AppException):

    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message, 401)


class UserBlockedException(AppException):

    def __init__(self, message: str = "User is blocked"):
        super().__init__(message, 403)


class ForbiddenException(AppException):

    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, 403)
