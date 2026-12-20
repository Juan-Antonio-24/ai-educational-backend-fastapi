from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, String, func, Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base
from app.api.model.Role import Role

if TYPE_CHECKING:
    from app.api.model.Teacher import Teacher
    from app.api.model.Student import Student
    from app.api.model.PasswordResetToken import PasswordResetToken

class User(Base):
    """Model representing an application user."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    
    last_name_paternal: Mapped[str] = mapped_column(String(100), nullable=False)

    last_name_maternal: Mapped[str | None] = mapped_column(String(100), nullable=True)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    profile_picture_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    role: Mapped[Role] = mapped_column(SQLAlchemyEnum(Role, name="user_role"), nullable=False)
    
    teacher: Mapped["Teacher | None"] = relationship(back_populates="user")
    
    student: Mapped["Student | None"] = relationship(back_populates="user")
    
    password_reset_tokens: Mapped[list["PasswordResetToken"]] = relationship(back_populates="user", cascade="all, delete-orphan")