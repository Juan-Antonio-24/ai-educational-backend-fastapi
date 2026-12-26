from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.config.security import require_roles
from app.api.dto.InformationSourceDTO import InformationSourceCreateDTO, InformationSourceFilterDTO, InformationSourcePaginatedResponseDTO, InformationSourceResponseDTO, InformationSourceUpdateDTO
from app.api.model.Role import ALL_ROLES, Role
from app.api.model.User import User
from app.api.service.InformationSourceService import InformationSourceService

router = APIRouter(prefix="/information-sources", tags=["Information Sources"])

@router.post("", response_model=InformationSourceResponseDTO, status_code=status.HTTP_201_CREATED)
def create(information_source_dto: InformationSourceCreateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> InformationSourceResponseDTO:
    """Create a new information source."""
    
    service = InformationSourceService(db)
    return service.create(information_source_dto)

@router.get("/{information_source_id}", response_model=InformationSourceResponseDTO, status_code=status.HTTP_200_OK)
def get_by_id(information_source_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> InformationSourceResponseDTO:
    """Retrieve an information source by its ID."""
    
    service = InformationSourceService(db)
    return service.get_by_id(information_source_id)

@router.get("", response_model=InformationSourcePaginatedResponseDTO, status_code=status.HTTP_200_OK)
def get_filtered(
    filters: Annotated[InformationSourceFilterDTO, Query()],
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.ADMIN))) -> InformationSourcePaginatedResponseDTO:
    """Retrieve filtered and paginated information sources."""

    service = InformationSourceService(db)
    return service.get_filtered(filters)

@router.put("/{information_source_id}", response_model=InformationSourceResponseDTO, status_code=status.HTTP_200_OK)
def update(information_source_id: int, information_source_dto: InformationSourceUpdateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> InformationSourceResponseDTO:
    """Update an existing information source."""
    
    service = InformationSourceService(db)

    return service.update(
        information_source_id,
        information_source_dto
    )

@router.delete("/{information_source_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(information_source_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> None:
    """Delete an existing information source."""
    
    service = InformationSourceService(db)
    service.delete(information_source_id)

    return None