from typing import TYPE_CHECKING
from sqlalchemy import Boolean, CheckConstraint, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.model.SubjectCareer import subjects_careers
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Career import Career
    from app.api.model.Unit import Unit

class Subject(Base):
    """Model representing an academic subject."""

    __tablename__ = "subjects"

    __table_args__ = (
        CheckConstraint(
            "practice_hours >= 0",
            name="check_subject_practice_hours"
        ),
        CheckConstraint(
            "theory_hours >= 0",
            name="check_subject_theory_hours"
        ),
        CheckConstraint(
            "total_hours >= 0",
            name="check_subject_total_hours"
        ),
        CheckConstraint(
            "total_hours = practice_hours + theory_hours",
            name="check_subject_total_hours_sum"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)

    characterization: Mapped[str] = mapped_column(Text, nullable=False)

    didactic_intention: Mapped[str] = mapped_column(Text, nullable=False)

    is_common_core: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    practice_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    theory_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    total_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    careers: Mapped[list["Career"]] = relationship(secondary=subjects_careers, back_populates="subjects")

    units: Mapped[list["Unit"]] = relationship(back_populates="subject", cascade="all, delete-orphan", order_by="Unit.number")