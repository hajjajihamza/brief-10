from app.modules.roles.models import Role
from app.modules.roles.schemas import RoleResponse


class RoleMapper:

    @staticmethod
    def to_response(role: Role) -> RoleResponse:
        return RoleResponse.model_validate(role)