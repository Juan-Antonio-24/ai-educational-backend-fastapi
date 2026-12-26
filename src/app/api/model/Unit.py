from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.model.UnitInformationSource import units_information_sources
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Subject import Subject
    from app.api.model.Subtopic import Subtopic
    from app.api.model.InformationSource import InformationSource

class Unit(Base):
    """Model representing an academic unit."""

    __tablename__ = "units"
    
    __table_args__ = (
        UniqueConstraint(
            "subject_id",
            "number",
            name="uq_unit_subject_number"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    number: Mapped[int] = mapped_column(Integer, nullable=False)

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    generic_competences: Mapped[str] = mapped_column(Text, nullable=False)

    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)

    subject: Mapped["Subject"] = relationship(back_populates="units")

    subtopics: Mapped[list["Subtopic"]] = relationship(back_populates="unit", cascade="all, delete-orphan", order_by="Subtopic.number")
    
    information_sources: Mapped[list["InformationSource"]] = relationship(secondary=units_information_sources, back_populates="units")