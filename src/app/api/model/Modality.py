from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Student import Student

class Modality(Base):
    """Model representing an academic modality."""
    __tablename__ = "modalities"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    
    students: Mapped[list["Student"]] = relationship(back_populates="modality")