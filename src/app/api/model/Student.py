from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Career import Career
    from app.api.model.Modality import Modality
    from app.api.model.User import User

class Student(Base):
    """Model representing a student."""
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)

    control_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    semester: Mapped[int] = mapped_column(Integer, nullable=False)

    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id"), nullable=False)

    modality_id: Mapped[int] = mapped_column(ForeignKey("modalities.id"), nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)

    career: Mapped["Career"] = relationship(back_populates="students")

    modality: Mapped["Modality"] = relationship(back_populates="students")

    user: Mapped["User"] = relationship(back_populates="student")