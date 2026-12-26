from typing import Annotated
from fastapi import APIRouter, Body, Depends, Query
from app.api.config.dependencies import get_user_service
from app.api.config.security import require_roles
from app.api.dto.StudentDTO import StudentCreateDTO
from app.api.dto.TeacherDTO import TeacherCreateDTO
from app.api.dto.UserDTO import UserCreateDTO, UserFilterDTO, UserPaginatedResponseDTO, UserResponseDTO, UserUpdateDTO
from app.api.model.Role import Role
from app.api.model.User import User
from app.api.service.UserService import UserService

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserResponseDTO, status_code=201)
def create(data: UserCreateDTO, service: UserService = Depends(get_user_service), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Create a new user and its associated profile."""
    
    return service.create(data)

@router.get("", response_model=UserPaginatedResponseDTO)
def get_filtered(
    filters: Annotated[UserFilterDTO, Query()],
    service: UserService = Depends(get_user_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> UserPaginatedResponseDTO:
    """Retrieve filtered and paginated users."""

    return service.get_filtered(filters)

@router.get("/{user_id}", response_model=UserResponseDTO)
def get_by_id(user_id: int, service: UserService = Depends(get_user_service), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Retrieve a user by ID."""

    return service.get_by_id(user_id)

@router.put("/{user_id}", response_model=UserResponseDTO)
def update(user_id: int, data: UserUpdateDTO, service: UserService = Depends(get_user_service), user: User = Depends(require_roles(Role.ADMIN))) -> UserResponseDTO:
    """Update a user's general information and associated profile."""

    return service.update(user_id, data)

@router.delete("/{user_id}", status_code=204)
def delete(user_id: int, service: UserService = Depends(get_user_service), user: User = Depends(require_roles(Role.ADMIN))) -> None:
    """Delete a user and its associated profile."""

    service.delete(user_id)
    return None

@router.patch("/{user_id}/role", response_model=UserResponseDTO)
def change_role(
    user_id: int,
    new_role: Role = Body(...),
    student: StudentCreateDTO | None = None,
    teacher: TeacherCreateDTO | None = None,
    service: UserService = Depends(get_user_service),
    user: User = Depends(require_roles(Role.ADMIN))
) -> UserResponseDTO:
    """Change a user's role and manage its associated profile."""

    return service.change_role(
        user_id,
        new_role,
        student,
        teacher
    )