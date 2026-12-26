from sqlalchemy import Column, ForeignKey, Table
from app.api.config.db import Base

subjects_careers = Table(
    "subjects_careers",
    Base.metadata,
    Column(
        "subject_id",
        ForeignKey("subjects.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "career_id",
        ForeignKey("careers.id", ondelete="CASCADE"),
        primary_key=True
    )
)