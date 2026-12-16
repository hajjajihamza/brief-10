from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.roles.enums import RoleName
from app.modules.users.models import User


class Role(Base):

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    nom: Mapped[RoleName] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    users = relationship(
        "User",
        back_populates="role"
    )