from sqlalchemy import exists, select
from sqlalchemy.orm import Session
from app.api.model.Subtopic import Subtopic

class SubtopicRepository:
    """Repository responsible for subtopic database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, subtopic_id: int) -> Subtopic | None:
        """Retrieve a subtopic by its primary key."""
        
        return self.db.get(Subtopic, subtopic_id)

    def get_by_unit_id(self, unit_id: int) -> list[Subtopic]:
        """Retrieve all subtopics belonging to a specific unit."""
        
        statement = (
            select(Subtopic)
            .where(Subtopic.unit_id == unit_id)
            .order_by(Subtopic.id)
        )
        return self.db.scalars(statement).all()

    def get_by_number_and_unit_id(self, number: str, unit_id: int) -> Subtopic | None:
        """Retrieve a subtopic by its number within a specific unit."""
        
        statement = select(Subtopic).where(
            Subtopic.number == number,
            Subtopic.unit_id == unit_id
        )
        return self.db.scalar(statement)

    def exists_by_number_and_unit_id(self, number: str, unit_id: int) -> bool:
        """Check whether a subtopic number already exists within a unit."""
        
        statement = select(
            exists().where(
                Subtopic.number == number,
                Subtopic.unit_id == unit_id
            )
        )
        return bool(self.db.scalar(statement))

    def create(self, subtopic: Subtopic) -> Subtopic:
        """Add a new subtopic to the database session."""
        
        self.db.add(subtopic)
        self.db.flush()
        self.db.refresh(subtopic)
        return subtopic

    def update(self, subtopic: Subtopic) -> Subtopic:
        """Update an existing subtopic."""
        
        self.db.flush()
        return subtopic

    def delete(self, subtopic: Subtopic) -> None:
        """Delete an existing subtopic from the database session."""
        
        self.db.delete(subtopic)
