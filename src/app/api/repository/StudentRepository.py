from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.api.model.Student import Student

class StudentRepository:
    """Repository responsible for student database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, student_id: int) -> Student | None:
        """Retrieve a student by their primary key."""
        statement = (
            select(Student)
            .options(
                selectinload(Student.career),
                selectinload(Student.modality)
            )
            .where(Student.id == student_id)
        )
        return self.db.scalar(statement)

    def get_by_user_id(self, user_id: int) -> Student | None:
        """Retrieve a student profile by its associated user ID."""
        statement = (
            select(Student)
            .options(
                selectinload(Student.career),
                selectinload(Student.modality)
            )
            .where(Student.user_id == user_id)
        )
        return self.db.scalar(statement)

    def get_by_control_number(self, control_number: str) -> Student | None:
        """Retrieve a student by their control number."""
        statement = select(Student).where(
            func.lower(Student.control_number) == control_number.lower()
        )
        return self.db.scalar(statement)

    def exists_by_control_number(self, control_number: str) -> bool:
        """Check whether a student with the given control number exists."""
        statement = select(Student.id).where(
            func.lower(Student.control_number) == control_number.lower()
        )
        return self.db.scalar(statement) is not None

    def create(self, student: Student) -> Student:
        """Add a student profile to the current database session."""
        self.db.add(student)
        self.db.flush()
        self.db.refresh(student)
        return student

    def delete(self, student: Student) -> None:
        """Delete a student profile from the current database session."""
        self.db.delete(student)
