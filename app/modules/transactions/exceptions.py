from app.core.exceptions import AppException


class TransactionNotFoundException(AppException):
    def __init__(self, message: str = "Transaction not found"):
        super().__init__(message, 404)


class TransactionRejectedException(AppException):
    def __init__(self, message: str):
        super().__init__(message, 400)


class InsufficientBalanceException(TransactionRejectedException):
    def __init__(self, message: str = "Insufficient account balance"):
        super().__init__(message)
