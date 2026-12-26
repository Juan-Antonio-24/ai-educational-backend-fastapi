from sqlalchemy import exists, select
from sqlalchemy.orm import Session, selectinload
from app.api.model.Unit import Unit

class UnitRepository:
    """Repository responsible for academic unit database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, unit_id: int) -> Unit | None:
        """Retrieve an academic unit by its ID."""
        
        return self.db.get(Unit, unit_id)

    def get_by_id_with_relationships(self, unit_id: int) -> Unit | None:
        """Retrieve an academic unit by its ID, including its subtopics and information sources."""
        
        statement = (
            select(Unit)
            .options(
                selectinload(Unit.subtopics),
                selectinload(Unit.information_sources)
            )
            .where(Unit.id == unit_id)
        )

        return self.db.scalar(statement)

    def get_by_subject_id(self, subject_id: int) -> list[Unit]:
        """Retrieve all academic units belonging to a subject."""
        
        statement = (
            select(Unit)
            .where(Unit.subject_id == subject_id)
            .order_by(Unit.number)
        )

        return self.db.scalars(statement).all()

    def get_by_number_and_subject_id(self, number: int, subject_id: int) -> Unit | None:
        """Retrieve an academic unit by its number within a specific subject."""
        
        statement = (
            select(Unit)
            .where(
                Unit.number == number,
                Unit.subject_id == subject_id
            )
        )

        return self.db.scalar(statement)

    def exists_by_number_and_subject_id(self, number: int, subject_id: int) -> bool:
        """Check whether an academic unit with the given number already exists within a subject."""
        
        statement = select(
            exists().where(
                Unit.number == number,
                Unit.subject_id == subject_id
            )
        )

        return bool(self.db.scalar(statement))

    def create(self, unit: Unit) -> Unit:
        """Add a new academic unit to the database session."""
        
        self.db.add(unit)
        self.db.flush()
        self.db.refresh(unit)

        return unit

    def update(self, unit: Unit) -> Unit:
        """Apply pending changes to an academic unit."""
        
        self.db.flush()

        return unit

    def delete(self, unit: Unit) -> None:
        """Mark an academic unit for deletion from the database session."""
        
        self.db.delete(unit)