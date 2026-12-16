from pydantic import BaseModel, ConfigDict

from app.modules.roles.enums import RoleName


class RoleCreate(BaseModel):
    nom: RoleName


class RoleResponse(BaseModel):
    id: int
    nom: RoleName

    # Allows Pydantic to read data directly from SQLAlchemy object attributes (ORM mode).
    model_config = ConfigDict(from_attributes=True)