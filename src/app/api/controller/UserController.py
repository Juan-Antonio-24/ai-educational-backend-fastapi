from typing import Annotated
from fastapi import APIRouter, Body, Depends, Query
from sqlalchemy.orm import Session
from app.api.config.db import get_db
from app.api.config.security import require_roles
from app.api.dto.StudentDTO import StudentCreateDTO
from app.api.dto.TeacherDTO import TeacherCreateDTO
from app.api.dto.UserDTO import UserCreateDTO, UserFilterDTO, UserPaginatedResponseDTO, UserResponseDTO, UserUpdateDTO
from app.api.model.Role import Role
from app.api.model.User import User
from app.api.repository.CareerRepository import CareerRepository
from app.api.repository.ModalityRepository import ModalityRepository
from app.api.repository.StudentRepository import StudentRepository
from app.api.repository.TeacherRepository import TeacherRepository
from app.api.repository.UserRepository import UserRepository
from app.api.service.UserService import UserService

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserResponseDTO, status_code=201)
def create(data: UserCreateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Create a new user and its associated profile."""
    
    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )
    
    return service.create(data)

@router.get("", response_model=UserPaginatedResponseDTO)
def get_filtered(
    filters: Annotated[UserFilterDTO, Query()],
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.ADMIN))
) -> UserPaginatedResponseDTO:
    """Retrieve filtered and paginated users."""
    
    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

    return service.get_filtered(filters)

@router.get("/{user_id}", response_model=UserResponseDTO)
def get_by_id(user_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Retrieve a user by ID."""
    
    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

    return service.get_by_id(user_id)

@router.put("/{user_id}", response_model=UserResponseDTO)
def update(user_id: int, data: UserUpdateDTO, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Update a user's general information and associated profile."""
    
    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

    return service.update(user_id, data)

@router.delete("/{user_id}", status_code=204)
def delete(user_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(Role.ADMIN))) -> None:
    """Delete a user and its associated profile."""
    
    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

    service.delete(user_id)
    return None

@router.patch("/{user_id}/role", response_model=UserResponseDTO)
def change_role(
    user_id: int,
    new_role: Role = Body(...),
    student: StudentCreateDTO | None = None,
    teacher: TeacherCreateDTO | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.ADMIN))
) -> UserResponseDTO:
    
    """Change a user's role and manage its associated profile."""

    user_repository = UserRepository(db)
    student_repository = StudentRepository(db)
    teacher_repository = TeacherRepository(db)
    career_repository = CareerRepository(db)
    modality_repository = ModalityRepository(db)

    service = UserService(
        db,
        user_repository,
        student_repository,
        teacher_repository,
        career_repository,
        modality_repository
    )

    return service.change_role(
        user_id,
        new_role,
        student,
        teacher
    )