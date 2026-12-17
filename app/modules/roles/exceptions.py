from app.core.exceptions import AppException

class RoleNotFoundException(AppException):
    def __init__(self, message: str = "Role not found"):
        super().__init__(message, 404)

class RoleAlreadyExistsException(AppException):
    def __init__(self, message: str = "Role already exists"):
        super().__init__(message, 409)
