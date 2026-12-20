from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base

if TYPE_CHECKING:
    from app.api.model.Teacher import Teacher
    from app.api.model.Student import Student

class Career(Base):
    """Model representing an academic career."""
    __tablename__ = "careers"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    
    teachers: Mapped[list["Teacher"]] = relationship(back_populates="academy")
    
    students: Mapped[list["Student"]] = relationship(back_populates="career")