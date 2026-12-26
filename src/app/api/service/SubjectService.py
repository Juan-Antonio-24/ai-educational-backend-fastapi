from math import ceil
from sqlalchemy.orm import Session
from app.api.dto.SubjectDTO import SubjectCreateDTO, SubjectFilterDTO, SubjectPaginatedResponseDTO, SubjectResponseDTO, SubjectTableResponseDTO, SubjectUpdateDTO
from app.api.exception.SubjectException import subject_code_already_exists, subject_not_found
from app.api.model.Subject import Subject
from app.api.repository.SubjectRepository import SubjectRepository
from app.api.service.SubjectSyncService import SubjectSyncService

class SubjectService:
    """Service responsible for academic subject business logic."""

    def __init__(
        self,
        db: Session,
        subject_repository: SubjectRepository,
        subject_sync_service: SubjectSyncService
    ):
        """Initialize the service with its database session and dependencies."""

        self.db = db
        self.subject_repository = subject_repository
        self.subject_sync_service = subject_sync_service

    def get_all(self) -> list[SubjectResponseDTO]:
        """Retrieve all academic subjects."""
        
        subjects = self.subject_repository.get_all()

        return [
            SubjectResponseDTO.model_validate(subject)
            for subject in subjects
        ]

    def get_by_id(self, subject_id: int) -> SubjectResponseDTO:
        """Retrieve an academic subject by its ID, including its relationships."""
        
        subject = self.subject_repository.get_by_id_with_relationships(subject_id)

        if subject is None:
            raise subject_not_found()

        return SubjectResponseDTO.model_validate(subject)

    def get_filtered(self, filters: SubjectFilterDTO) -> SubjectPaginatedResponseDTO:
        """Retrieve academic subjects using filters and pagination."""
        
         # Calculate pagination values.
        skip = (filters.page - 1) * filters.per_page
        limit = filters.per_page

        # Retrieve filtered subjects and total count.
        subjects = self.subject_repository.get_filtered(
            filters,
            skip,
            limit
        )

        total = self.subject_repository.count_filtered(filters)

        # Calculate the total number of pages.
        pages = ceil(total / filters.per_page) if total > 0 else 0

        # Build the table response items.
        items = []

        for subject in subjects:
            items.append(
                SubjectTableResponseDTO(
                    id=subject.id,
                    name=subject.name,
                    code=subject.code,
                    theory_hours=subject.theory_hours,
                    practice_hours=subject.practice_hours,
                    total_hours=subject.total_hours,
                    is_common_core=subject.is_common_core,
                    careers=[career.name for career in subject.careers]
                )
            )

        # Return the paginated response.
        return SubjectPaginatedResponseDTO(
            items=items,
            page=filters.page,
            per_page=filters.per_page,
            total=total,
            pages=pages,
            has_prev=filters.page > 1,
            has_next=filters.page < pages
        )

    def create(self, dto: SubjectCreateDTO) -> SubjectResponseDTO:
        """Create an academic subject and associate its careers."""

        # Check whether the subject code is already registered.
        code = dto.code.strip()

        if self.subject_repository.exists_by_code(code):
            raise subject_code_already_exists()

        # Validate the career associations.
        self.subject_sync_service.validate_careers(
            dto.career_ids,
            dto.is_common_core
        )

        try:
            # Calculate the total number of hours.
            total_hours = dto.practice_hours + dto.theory_hours

            # Create the subject.
            subject = Subject(
                name=dto.name.strip(),
                code=code,
                characterization=dto.characterization.strip(),
                didactic_intention=dto.didactic_intention.strip(),
                is_common_core=dto.is_common_core,
                practice_hours=dto.practice_hours,
                theory_hours=dto.theory_hours,
                total_hours=total_hours
            )

            self.subject_repository.create(subject)

            # Associate the subject with its careers.
            self.subject_sync_service.sync_careers(
                subject,
                dto.career_ids
            )

            # Synchronize the subject units.
            self.subject_sync_service.sync_units(
                subject,
                dto.units
            )

            self.db.commit()

            # Retrieve the subject with its relationships.
            subject = self.subject_repository.get_by_id_with_relationships(
                subject.id
            )

            return SubjectResponseDTO.model_validate(subject)

        except Exception:
            self.db.rollback()
            raise

    def update(self, subject_id: int, dto: SubjectUpdateDTO) -> SubjectResponseDTO:
        """Update an academic subject and synchronize its relationships."""
        
        # Retrieve the subject with its relationships.
        subject = self.subject_repository.get_by_id_with_relationships(subject_id)

        if subject is None:
            raise subject_not_found()

        # Extract only the fields submitted by the client.
        update_data = dto.model_dump(exclude_unset=True)

        # Check whether the subject code is already registered.
        if "code" in update_data:
            code = update_data["code"].strip()

            if self.subject_repository.exists_by_code(code, exclude_id=subject_id):
                raise subject_code_already_exists()

            subject.code = code

        # Determine the final common core status.
        is_common_core = update_data.get(
            "is_common_core",
            subject.is_common_core
        )

        # Determine the final career IDs.
        career_ids = update_data.get(
            "career_ids",
            [career.id for career in subject.careers]
        )

        # Validate the career associations.
        self.subject_sync_service.validate_careers(
            career_ids,
            is_common_core
        )

        try:
            # Update the subject attributes.
            for field in (
                "name",
                "characterization",
                "didactic_intention"
            ):
                if field in update_data:
                    setattr(subject, field, update_data[field].strip())

            if "is_common_core" in update_data:
                subject.is_common_core = is_common_core

            if "practice_hours" in update_data:
                subject.practice_hours = update_data["practice_hours"]

            if "theory_hours" in update_data:
                subject.theory_hours = update_data["theory_hours"]

            # Recalculate the total number of hours.
            subject.total_hours = (
                subject.practice_hours + subject.theory_hours
            )

            # Synchronize the career associations.
            if "career_ids" in update_data:
                self.subject_sync_service.sync_careers(
                    subject,
                    career_ids
                )

            # Synchronize the subject units.
            if "units" in update_data:
                self.subject_sync_service.sync_units(
                    subject,
                    dto.units
                )

            self.subject_repository.update(subject)

            self.db.commit()

            # Retrieve the updated subject with its relationships.
            subject = self.subject_repository.get_by_id_with_relationships(
                subject_id
            )

            return SubjectResponseDTO.model_validate(subject)

        except Exception:
            self.db.rollback()
            raise

    def delete(self, subject_id: int) -> None:
        """Delete an academic subject and its dependent relationships."""
        
        # Retrieve the subject.
        subject = self.subject_repository.get_by_id(subject_id)

        if subject is None:
            raise subject_not_found()

        try:
            # Delete the subject.
            self.subject_repository.delete(subject)

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise