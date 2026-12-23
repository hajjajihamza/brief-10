class AppException(Exception):

    def __init__(
        self,
        message: str,
        status_code: int = 400
    ):
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class InvalidTokenException(AppException):
    def __init__(self): super().__init__("Token invalide", 401)
class TokenExpiredException(AppException):
    def __init__(self): super().__init__("Token expiré", 401)
class WrongTokenTypeException(AppException):
    def __init__(self): super().__init__("Type de token incorrect", 401)