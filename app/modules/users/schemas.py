from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.users.enums import UserStatus


class UserCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
    id_role: int = Field(gt=0)


class UserUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    statut: UserStatus | None = None


class UserResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: EmailStr
    statut: UserStatus
    id_role: int

    # Allows Pydantic to read data directly from SQLAlchemy object attributes (ORM mode).
    model_config = ConfigDict(from_attributes=True)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"