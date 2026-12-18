from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Affectation(Base):
    __tablename__ = "affectations"
    __table_args__ = (
        UniqueConstraint("id_gestionnaire", "id_client"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    date_affectation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    id_gestionnaire: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    id_client: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )

    gestionnaire = relationship("User", foreign_keys=[id_gestionnaire])

    client = relationship("User", foreign_keys=[id_client])
