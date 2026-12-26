from sqlalchemy import exists, func, or_, select
from sqlalchemy.orm import Session, selectinload
from app.api.dto.SubjectDTO import SubjectFilterDTO
from app.api.model.Career import Career
from app.api.model.Subject import Subject
from app.api.model.Unit import Unit

class SubjectRepository:
    """Repository responsible for subject database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_all(self) -> list[Subject]:
        """Retrieve all subjects."""
        
        statement = select(Subject).order_by(Subject.id)
        return self.db.scalars(statement).all()

    def get_by_id(self, subject_id: int) -> Subject | None:
        """Retrieve a subject by its ID."""
        
        return self.db.get(Subject, subject_id)

    def get_by_id_with_relationships(self, subject_id: int) -> Subject | None:
        """Retrieve a subject by its ID, including its careers, units, subtopics, and information sources."""

        statement = (
            select(Subject)
            .options(
                selectinload(Subject.careers),
                selectinload(Subject.units).selectinload(Unit.subtopics),
                selectinload(Subject.units).selectinload(Unit.information_sources)
            )
            .where(Subject.id == subject_id)
        )

        return self.db.scalar(statement)

    def get_by_code(self, code: str) -> Subject | None:
        """Retrieve a subject by its unique code."""
        
        statement = select(Subject).where(
            func.lower(Subject.code) == code.lower()
        )

        return self.db.scalar(statement)

    def _apply_filters(self, statement, filters: SubjectFilterDTO):
        """Apply the specified filters to a subject query."""

        if filters.name and filters.name.strip():
            statement = statement.where(
                func.unaccent(Subject.name).ilike(
                    func.unaccent(f"%{filters.name.strip()}%")
                )
            )

        if filters.code and filters.code.strip():
            statement = statement.where(
                func.unaccent(Subject.code).ilike(
                    func.unaccent(f"%{filters.code.strip()}%")
                )
            )

        if filters.theory_hours is not None:
            statement = statement.where(
                Subject.theory_hours == filters.theory_hours
            )

        if filters.practice_hours is not None:
            statement = statement.where(
                Subject.practice_hours == filters.practice_hours
            )

        if filters.total_hours is not None:
            statement = statement.where(
                Subject.total_hours == filters.total_hours
            )

        if filters.career:
            statement = statement.where(
                Subject.careers.any(Career.id.in_(filters.career))
            )

        if filters.is_common_core is not None:
            statement = statement.where(
                Subject.is_common_core == filters.is_common_core
            )

        return statement

    def get_filtered(self, filters: SubjectFilterDTO, skip: int, limit: int) -> list[Subject]:
        """Retrieve subjects matching the specified filters."""
        
        statement = select(Subject)

        statement = self._apply_filters(statement, filters)

        statement = (
            statement
            .order_by(Subject.id)
            .offset(skip)
            .limit(limit)
        )

        return self.db.scalars(statement).all()

    def count_filtered(self, filters: SubjectFilterDTO) -> int:
        """Count subjects matching the specified filters."""
        
        statement = select(func.count(Subject.id))

        statement = self._apply_filters(statement, filters)

        return self.db.scalar(statement) or 0

    def create(self, subject: Subject) -> Subject:
        """Add a new subject to the database session."""
        
        self.db.add(subject)
        self.db.flush()
        self.db.refresh(subject)

        return subject

    def update(self, subject: Subject) -> Subject:
        """Update an existing subject."""
        
        self.db.flush()

        return subject

    def delete(self, subject: Subject) -> None:
        """Delete an existing subject."""

        self.db.delete(subject)

    def exists_by_code(self, code: str, exclude_id: int | None = None) -> bool:
        """Check whether a subject code already exists, optionally excluding a specific subject."""

        conditions = [Subject.code == code]

        if exclude_id is not None:
            conditions.append(Subject.id != exclude_id)

        statement = select(
            exists().where(*conditions)
        )

        return bool(self.db.scalar(statement))