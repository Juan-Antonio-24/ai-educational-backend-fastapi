from sqlalchemy import Column, ForeignKey, Table
from app.api.config.db import Base

units_information_sources = Table(
    "units_information_sources",
    Base.metadata,
    Column(
        "unit_id",
        ForeignKey("units.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "information_source_id",
        ForeignKey("information_sources.id", ondelete="CASCADE"),
        primary_key=True
    )
)