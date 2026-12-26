from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session
from app.api.model.Career import Career

class CareerRepository:
    """Repository responsible for career database operations."""
    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, career_id: int) -> Career | None:
        """Retrieve a career by its primary key."""
        return self.db.get(Career, career_id)

    def get_all(self) -> list[Career]:
        """Retrieve all available careers."""
        return self.db.scalars(select(Career)).all()

    def exists_by_name(self, name: str) -> bool:
        """Check whether a career with the given name exists."""
        query = select(
            exists().where(
                func.unaccent(func.lower(Career.name))
                == func.unaccent(func.lower(name))
            )
        )
        return bool(self.db.scalar(query))

    def save(self, career: Career) -> Career:
        """Add a new career to the current database session."""
        self.db.add(career)
        self.db.flush()
        self.db.refresh(career)
        return career

    def exists_by_name_and_id_not(self, name: str, career_id: int) -> bool:
        """Check whether another career has the same name."""
        query = select(
            exists().where(
                (
                    func.unaccent(func.lower(Career.name))
                    == func.unaccent(func.lower(name))
                )
                & (Career.id != career_id)
            )
        )
        return bool(self.db.scalar(query))

    def update(self, career: Career) -> Career:
        """Update an existing career."""
        self.db.flush()
        return career

    def delete(self, career: Career) -> None:
        """Delete a career from the current database session."""
        self.db.delete(career)
        
    def get_by_ids(self, career_ids: list[int]) -> list[Career]:
        """Retrieve multiple careers by their primary keys."""
        if not career_ids:
            return []

        return self.db.scalars(
            select(Career).where(Career.id.in_(career_ids))
        ).all()