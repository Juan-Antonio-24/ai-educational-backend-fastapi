from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.api.model.Teacher import Teacher

class TeacherRepository:
    """Repository responsible for teacher database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, teacher_id: int) -> Teacher | None:
        """Retrieve a teacher by their primary key."""

        statement = (
            select(Teacher)
            .options(
                selectinload(Teacher.academy)
            )
            .where(Teacher.id == teacher_id)
        )

        return self.db.scalar(statement)

    def get_by_user_id(self, user_id: int) -> Teacher | None:
        """Retrieve a teacher profile by its associated user ID."""

        statement = (
            select(Teacher)
            .options(
                selectinload(Teacher.academy)
            )
            .where(Teacher.user_id == user_id)
        )

        return self.db.scalar(statement)

    def get_by_fingerprint_number(self, fingerprint_number: str) -> Teacher | None:
        """Retrieve a teacher by their fingerprint number."""
        statement = select(Teacher).where(
            Teacher.fingerprint_number == fingerprint_number
        )
        return self.db.scalar(statement)

    def exists_by_fingerprint_number(self, fingerprint_number: str) -> bool:
        """Check whether a teacher with the given fingerprint number exists."""
        statement = select(Teacher.id).where(
            Teacher.fingerprint_number == fingerprint_number
        )
        return self.db.scalar(statement) is not None

    def create(self, teacher: Teacher) -> Teacher:
        """Add a teacher profile to the current database session."""
        self.db.add(teacher)
        self.db.flush()
        self.db.refresh(teacher)
        return teacher

    def delete(self, teacher: Teacher) -> None:
        """Delete a teacher profile from the current database session."""
        self.db.delete(teacher)
