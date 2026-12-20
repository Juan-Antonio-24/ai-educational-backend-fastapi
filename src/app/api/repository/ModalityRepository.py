from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session
from app.api.model.Modality import Modality

class ModalityRepository:
    """Repository responsible for modality database operations."""
    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        self.db = db

    def get_by_id(self, modality_id: int) -> Modality | None:
        """Retrieve a modality by its primary key."""
        return self.db.get(Modality, modality_id)

    def get_all(self) -> list[Modality]:
        """Retrieve all available modalities."""
        return self.db.scalars(select(Modality)).all()

    def exists_by_name(self, name: str) -> bool:
        """Check whether a modality with the given name exists."""
        query = select(
            exists().where(
                func.unaccent(func.lower(Modality.name))
                == func.unaccent(func.lower(name))
            )
        )
        return bool(self.db.scalar(query))

    def save(self, modality: Modality) -> Modality:
        """Add a new modality to the current database session."""
        self.db.add(modality)
        self.db.flush()
        self.db.refresh(modality)
        return modality

    def exists_by_name_and_id_not(self, name: str, modality_id: int) -> bool:
        """Check whether another modality has the same name."""
        query = select(
            exists().where(
                (
                    func.unaccent(func.lower(Modality.name))
                    == func.unaccent(func.lower(name))
                )
                & (Modality.id != modality_id)
            )
        )
        return bool(self.db.scalar(query))

    def update(self, modality: Modality) -> Modality:
        """Update an existing modality."""
        self.db.flush()
        return modality

    def delete(self, modality: Modality) -> None:
        """Delete a modality from the current database session."""
        self.db.delete(modality)