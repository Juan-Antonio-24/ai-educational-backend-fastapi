from sqlalchemy.orm import Session
from app.api.dto.InformationSourceDTO import InformationSourceCreateDTO, InformationSourceFilterDTO, InformationSourcePaginatedResponseDTO, InformationSourceResponseDTO, InformationSourceTableResponseDTO, InformationSourceUpdateDTO
from app.api.exception.InformationSourceException import information_source_already_exists, information_source_invalid, information_source_not_found
from app.api.model.InformationSource import InformationSource
from app.api.repository.InformationSourceRepository import InformationSourceRepository

class InformationSourceService:
    """Service responsible for information source business logic."""

    def __init__(self, db: Session):
        """Initialize the service with a database session."""
        self.db = db
        self.repository = InformationSourceRepository(db)

    def create(self, information_source_dto: InformationSourceCreateDTO) -> InformationSourceResponseDTO:
        """Create a new information source."""
        
        source = " ".join(information_source_dto.source.split())

        if self.repository.exists_by_source_and_type(source, information_source_dto.type):
            raise information_source_already_exists()

        information_source = InformationSource(
            source=source,
            type=information_source_dto.type
        )

        try:
            saved_information_source = self.repository.create(information_source)
            self.db.commit()

            return InformationSourceResponseDTO.model_validate(
                saved_information_source
            )

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, information_source_id: int) -> InformationSourceResponseDTO:
        """Retrieve an information source by its ID."""
        
        information_source = self.repository.get_by_id(information_source_id)

        if information_source is None:
            raise information_source_not_found()

        return InformationSourceResponseDTO.model_validate(information_source)

    def get_all(self) -> list[InformationSourceResponseDTO]:
        """Retrieve all available information sources."""
        
        information_sources = self.repository.get_all()

        return [
            InformationSourceResponseDTO.model_validate(information_source)
            for information_source in information_sources
        ]

    def get_filtered(self, filters: InformationSourceFilterDTO) -> InformationSourcePaginatedResponseDTO:
        """Retrieve filtered and paginated information sources."""
        
        skip = (filters.page - 1) * filters.per_page

        information_sources = self.repository.get_filtered(
            filters,
            skip,
            filters.per_page
        )

        total = self.repository.count_filtered(filters)

        pages = (total + filters.per_page - 1) // filters.per_page

        return InformationSourcePaginatedResponseDTO(
            items=[
                InformationSourceTableResponseDTO.model_validate(information_source)
                for information_source in information_sources
            ],
            page=filters.page,
            per_page=filters.per_page,
            total=total,
            pages=pages,
            has_prev=filters.page > 1,
            has_next=filters.page < pages
        )

    def update(self, information_source_id: int, information_source_dto: InformationSourceUpdateDTO) -> InformationSourceResponseDTO:
        """Update an existing information source after validating its data."""
        
        information_source = self.repository.get_by_id(information_source_id)

        if information_source is None:
            raise information_source_not_found()

        update_data = information_source_dto.model_dump(exclude_unset=True)

        source = information_source.source
        source_type = information_source.type

        if "source" in update_data:
            source = " ".join(update_data["source"].split())

            if not source:
                raise information_source_invalid()

        if "type" in update_data:
            source_type = update_data["type"]

        if self.repository.exists_by_source_and_type(
            source,
            source_type,
            exclude_id=information_source_id
        ):
            raise information_source_already_exists()

        try:
            information_source.source = source
            information_source.type = source_type

            updated_information_source = self.repository.update(information_source)

            self.db.commit()

            return InformationSourceResponseDTO.model_validate(
                updated_information_source
            )

        except Exception:
            self.db.rollback()
            raise

    def delete(self, information_source_id: int) -> None:
        """Delete an existing information source by its ID."""
        
        information_source = self.repository.get_by_id(information_source_id)

        if information_source is None:
            raise information_source_not_found()

        try:
            self.repository.delete(information_source)

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise