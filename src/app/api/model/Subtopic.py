from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Unit import Unit

class Subtopic(Base):
    """Model representing an academic subtopic."""

    __tablename__ = "subtopics"
    
    __table_args__ = (
        UniqueConstraint(
            "unit_id",
            "number",
            name="uq_subtopic_unit_number"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    number: Mapped[str] = mapped_column(String(20), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    unit_id: Mapped[int] = mapped_column(ForeignKey("units.id", ondelete="CASCADE"), nullable=False)

    unit: Mapped["Unit"] = relationship(back_populates="subtopics")