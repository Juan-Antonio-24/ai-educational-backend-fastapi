from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.config.security import require_roles
from app.api.dto.CareerDTO import CareerCreateDTO, CareerResponseDTO, CareerUpdateDTO
from app.api.model.Career import Career
from app.api.model.Role import Role
from app.api.model.User import User
from app.api.service.CareerService import CareerService

router = APIRouter(prefix="/careers", tags=["Careers"])

@router.post("", response_model=CareerResponseDTO, status_code=status.HTTP_201_CREATED)
def create(career_dto: CareerCreateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> CareerResponseDTO:
    """Create a new career."""
    career = Career(name=career_dto.name)
    service = CareerService(db)
    created_career = service.create(career)
    return created_career

@router.get("", response_model=list[CareerResponseDTO], status_code=status.HTTP_200_OK)
def get_all(db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.TEACHER, Role.STUDENT))) -> list[CareerResponseDTO]:
    """Retrieve all available careers."""
    service = CareerService(db)
    careers = service.get_all()
    return careers

@router.get("/{career_id}", response_model=CareerResponseDTO, status_code=status.HTTP_200_OK)
def get_by_id(career_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN, Role.TEACHER, Role.STUDENT))) -> CareerResponseDTO:
    """Retrieve a career by its ID."""
    service = CareerService(db)
    career = service.get_by_id(career_id)
    return career

@router.put("/{career_id}", response_model=CareerResponseDTO, status_code=status.HTTP_200_OK)
def update(career_id: int, career_dto: CareerUpdateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> CareerResponseDTO:
    """Update an existing career."""
    career = Career(name=career_dto.name)
    service = CareerService(db)
    updated_career = service.update(career_id, career)
    return updated_career

@router.delete("/{career_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(career_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> None:
    """Delete an existing career."""
    service = CareerService(db)
    service.delete(career_id)
    return None