from pydantic import BaseModel, ConfigDict

from app.modules.roles.enums import RoleName


class RoleCreate(BaseModel):
    nom: RoleName


class RoleResponse(BaseModel):
    id: int
    nom: RoleName

    model_config = ConfigDict(from_attributes=True)