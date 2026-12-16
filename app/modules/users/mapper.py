from app.modules.users.models import User
from app.modules.users.schemas import UserResponse


class UserMapper:

    @staticmethod
    def to_response(user: User) -> UserResponse:
        return UserResponse.model_validate(user)