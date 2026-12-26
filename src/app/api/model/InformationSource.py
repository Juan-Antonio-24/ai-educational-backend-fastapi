from typing import TYPE_CHECKING
from sqlalchemy import Integer, Text, Enum as SQLAlchemyEnum, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.api.config.db import Base
from app.api.model.InformationSourceType import InformationSourceType
from app.api.model.UnitInformationSource import units_information_sources

if TYPE_CHECKING:
    from app.api.model.Unit import Unit


class InformationSource(Base):
    """Model representing an information source."""

    __tablename__ = "information_sources"
    
    __table_args__ = (
        UniqueConstraint(
            "source",
            "type",
            name="uq_information_source_source_type"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    source: Mapped[str] = mapped_column(Text, nullable=False)

    type: Mapped[InformationSourceType] = mapped_column(SQLAlchemyEnum(InformationSourceType, name="information_source_type"), nullable=False)

    units: Mapped[list["Unit"]] = relationship(secondary=units_information_sources, back_populates="information_sources")