from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Career import Career
    from app.api.model.User import User

class Teacher(Base):
    """Model representing a teacher."""
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)

    fingerprint_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    academy_id: Mapped[int] = mapped_column(ForeignKey("careers.id"), nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True,nullable=False)

    academy: Mapped["Career"] = relationship(back_populates="teachers")

    user: Mapped["User"] = relationship(back_populates="teacher")