from sqlalchemy.orm import Session
from app.api.exception.CareerException import career_already_exists, career_not_found
from app.api.model.Career import Career
from app.api.repository.CareerRepository import CareerRepository

class CareerService:
    """Service responsible for career business logic."""
    def __init__(self, db: Session):
        """Initialize the service with a database session."""
        self.db = db
        self.repository = CareerRepository(db)

    def create(self, career: Career) -> Career:
        """Create a new career after checking for duplicate names."""
        career.name = career.name.strip()
        if self.repository.exists_by_name(career.name):
            raise career_already_exists(career.name)

        try:
            saved_career = self.repository.save(career)
            self.db.commit()
            return saved_career
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, career_id: int) -> Career:
        """Retrieve a career by its ID."""
        career = self.repository.get_by_id(career_id)
        if career is None:
            raise career_not_found()
        return career

    def get_all(self) -> list[Career]:
        """Retrieve all available careers."""
        return self.repository.get_all()

    def update(self, career_id: int, career: Career) -> Career:
        """Update an existing career after validating its name."""
        career.name = career.name.strip()
        existing_career = self.repository.get_by_id(career_id)

        if existing_career is None:
            raise career_not_found()

        if self.repository.exists_by_name_and_id_not(career.name, career_id):
            raise career_already_exists(career.name)

        try:
            existing_career.name = career.name
            updated_career = self.repository.update(existing_career)
            self.db.commit()
            return updated_career
        except Exception:
            self.db.rollback()
            raise

    def delete(self, career_id: int) -> None:
        """Delete an existing career by its ID."""
        existing_career = self.repository.get_by_id(career_id)

        if existing_career is None:
            raise career_not_found()
        
        try:
            self.repository.delete(existing_career)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise