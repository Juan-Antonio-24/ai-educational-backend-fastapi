from fastapi import APIRouter, Depends,status
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.config.security import require_roles
from app.api.dto.ModalityDTO import ModalityCreateDTO, ModalityResponseDTO, ModalityUpdateDTO
from app.api.model.Modality import Modality
from app.api.model.Role import ALL_ROLES, Role
from app.api.model.User import User
from app.api.service.ModalityService import ModalityService

router = APIRouter(prefix="/modalities", tags=["Modalities"])

@router.post("", response_model=ModalityResponseDTO, status_code=status.HTTP_201_CREATED)
def create(modality_dto: ModalityCreateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> ModalityResponseDTO:
    """Create a new modality."""
    modality = Modality(name=modality_dto.name)
    service = ModalityService(db)
    created_modality = service.create(modality)
    return created_modality

@router.get("", response_model=list[ModalityResponseDTO], status_code=status.HTTP_200_OK, )
def get_all(db: Session = Depends(get_db), user: User = Depends(require_roles(*ALL_ROLES))) -> list[ModalityResponseDTO]:
    """Retrieve all available modalities."""
    service = ModalityService(db)
    modalities = service.get_all()
    return modalities

@router.get("/{modality_id}", response_model=ModalityResponseDTO, status_code=status.HTTP_200_OK)
def get_by_id(modality_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(*ALL_ROLES))) -> ModalityResponseDTO:
    """Retrieve a modality by its ID."""
    service = ModalityService(db)
    modality = service.get_by_id(modality_id)
    return modality

@router.put("/{modality_id}", response_model=ModalityResponseDTO, status_code=status.HTTP_200_OK)
def update(modality_id: int, modality_dto: ModalityUpdateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> ModalityResponseDTO:
    """Update an existing modality."""
    modality = Modality(name=modality_dto.name)
    service = ModalityService(db)
    updated_modality = service.update(modality_id, modality)
    return updated_modality

@router.delete("/{modality_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(modality_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> None:
    """Delete an existing modality."""
    service = ModalityService(db)
    service.delete(modality_id)
    return None