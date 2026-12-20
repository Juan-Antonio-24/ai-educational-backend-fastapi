from sqlalchemy.orm import Session
from app.api.exception.ModalityException import modality_already_exists, modality_not_found
from app.api.model.Modality import Modality
from app.api.repository.ModalityRepository import ModalityRepository

class ModalityService:
    """Service responsible for modality business logic."""
    def __init__(self, db: Session):
        """Initialize the service with a database session."""
        self.db = db
        self.repository = ModalityRepository(db)

    def create(self, modality: Modality) -> Modality:
        """Create a new modality after checking for duplicate names."""
        modality.name = modality.name.strip()
        if self.repository.exists_by_name(modality.name):
            raise modality_already_exists(modality.name)

        try:
            saved_modality = self.repository.save(modality)
            self.db.commit()
            return saved_modality
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, modality_id: int) -> Modality:
        """Retrieve a modality by its ID."""
        modality = self.repository.get_by_id(modality_id)
        
        if modality is None:
            raise modality_not_found()
        
        return modality
        
    def get_all(self) -> list[Modality]:
        """Retrieve all available modalities."""
        return self.repository.get_all()

    def update(self, modality_id: int, modality: Modality) -> Modality:
        """Update an existing modality after validating its name."""
        modality.name = modality.name.strip()
        existing_modality = self.repository.get_by_id(modality_id)
        
        if existing_modality is None:
            raise modality_not_found()
        
        if self.repository.exists_by_name_and_id_not(modality.name, modality_id):
            raise modality_already_exists(modality.name)
        
        try:
            existing_modality.name = modality.name
            updated_modality = self.repository.update(existing_modality)
            self.db.commit()
            return updated_modality
        except Exception:
            self.db.rollback()
            raise

    def delete(self, modality_id: int) -> None:
        """Delete an existing modality by its ID."""
        existing_modality = self.repository.get_by_id(modality_id)
        
        if existing_modality is None:
            raise modality_not_found()
        
        try:
            self.repository.delete(existing_modality)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise