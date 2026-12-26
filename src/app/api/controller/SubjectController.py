from typing import Annotated
from fastapi import APIRouter, Depends, Query, status
from app.api.config.dependencies import get_subject_service
from app.api.config.security import require_roles
from app.api.dto.SubjectDTO import SubjectCreateDTO, SubjectFilterDTO, SubjectPaginatedResponseDTO, SubjectResponseDTO, SubjectUpdateDTO
from app.api.model.Role import Role
from app.api.model.User import User
from app.api.service.SubjectService import SubjectService

router = APIRouter(prefix="/subjects", tags=["Subjects"])

@router.post("", response_model=SubjectResponseDTO, status_code=status.HTTP_201_CREATED)
def create(
    dto: SubjectCreateDTO, 
    service: SubjectService = Depends(get_subject_service), 
    user: User = Depends(require_roles(Role.ADMIN))
) -> SubjectResponseDTO:
    """Create a new academic subject."""
    
    return service.create(dto)

@router.get("", response_model=SubjectPaginatedResponseDTO)
def get_filtered(
    filters: Annotated[SubjectFilterDTO, Query()],
    service: SubjectService = Depends(get_subject_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> SubjectPaginatedResponseDTO:
    """Retrieve filtered and paginated academic subjects."""
    
    return service.get_filtered(filters)

@router.get("/{subject_id}", response_model=SubjectResponseDTO)
def get_by_id(
    subject_id: int,
    service: SubjectService = Depends(get_subject_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> SubjectResponseDTO:
    """Retrieve an academic subject by ID."""
    
    return service.get_by_id(subject_id)

@router.put("/{subject_id}", response_model=SubjectResponseDTO)
def update(
    subject_id: int,
    dto: SubjectUpdateDTO,
    service: SubjectService = Depends(get_subject_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> SubjectResponseDTO:
    """Update an existing academic subject and its associated relationships."""
    
    return service.update(subject_id, dto)

@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    subject_id: int,
    service: SubjectService = Depends(get_subject_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> None:
    """Delete an academic subject and its dependent relationships."""
    
    service.delete(subject_id)
    return None