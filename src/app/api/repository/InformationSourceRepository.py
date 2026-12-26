from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session
from app.api.dto.InformationSourceDTO import InformationSourceFilterDTO
from app.api.model.InformationSource import InformationSource
from app.api.model.InformationSourceType import InformationSourceType

class InformationSourceRepository:
    """Repository responsible for information source database operations."""

    def __init__(self, db: Session):
        """Initialize the repository with a database session."""
        
        self.db = db

    def get_all(self) -> list[InformationSource]:
        """Retrieve all information sources."""
        
        statement = select(InformationSource).order_by(InformationSource.id)
        return self.db.scalars(statement).all()

    def get_by_id(self, information_source_id: int) -> InformationSource | None:
        """Retrieve an information source by its ID."""
        
        return self.db.get(InformationSource, information_source_id)
    
    def get_by_ids(self, information_source_ids: list[int]) -> list[InformationSource]:
        """Retrieve multiple information sources by their primary keys."""

        if not information_source_ids:
            return []

        statement = select(InformationSource).where(
            InformationSource.id.in_(information_source_ids)
        )

        return self.db.scalars(statement).all()

    def _apply_filters(self, statement: Select, filters: InformationSourceFilterDTO) -> Select:
        """Apply the specified filters to an information source query."""
        
        if filters.source and filters.source.strip():
            statement = statement.where(
                func.unaccent(InformationSource.source).ilike(
                    func.unaccent(f"%{filters.source.strip()}%")
                )
            )

        if filters.type is not None:
            statement = statement.where(
                InformationSource.type == filters.type
            )

        return statement

    def get_filtered(self, filters: InformationSourceFilterDTO, skip: int, limit: int) -> list[InformationSource]:
        """Retrieve information sources matching the specified filters."""
        
        statement = select(InformationSource)

        statement = self._apply_filters(statement, filters)

        statement = (
            statement
            .order_by(InformationSource.id)
            .offset(skip)
            .limit(limit)
        )

        return self.db.scalars(statement).all()

    def count_filtered(self, filters: InformationSourceFilterDTO) -> int:
        """Count information sources matching the specified filters."""
        
        statement = select(func.count(InformationSource.id))
        
        statement = self._apply_filters(statement, filters)
        
        return self.db.scalar(statement) or 0

    def create(self, information_source: InformationSource) -> InformationSource:
        """Add a new information source to the database session."""
        
        self.db.add(information_source)
        self.db.flush()
        self.db.refresh(information_source)

        return information_source

    def update(self, information_source: InformationSource) -> InformationSource:
        """Update an existing information source."""
        self.db.flush()
        
        return information_source

    def delete(self, information_source: InformationSource) -> None:
        """Delete an existing information source."""
        
        self.db.delete(information_source)

    def exists_by_source_and_type(
        self,
        source: str,
        source_type: InformationSourceType,
        exclude_id: int | None = None
    ) -> bool:
        """Check whether an information source with the same text and type exists."""
        
        statement = select(InformationSource.id).where(
            func.unaccent(InformationSource.source).ilike(
                func.unaccent(source)
            ),
            InformationSource.type == source_type
        )

        if exclude_id is not None:
            statement = statement.where(
                InformationSource.id != exclude_id
            )

        return self.db.scalar(statement) is not None