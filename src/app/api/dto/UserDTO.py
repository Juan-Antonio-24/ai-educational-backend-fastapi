from datetime import datetime
from typing import Annotated, Literal
from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, model_validator
from app.api.model.Role import Role
from app.api.dto.StudentDTO import StudentCreateDTO, StudentResponseDTO, StudentUpdateDTO
from app.api.dto.TeacherDTO import TeacherCreateDTO, TeacherResponseDTO, TeacherUpdateDTO

class UserCreateDTO(BaseModel):
    """DTO for creating a user and its corresponding profile."""

    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    last_name_paternal: str = Field(min_length=1, max_length=100)
    last_name_maternal: str | None = Field(default=None, max_length=100)
    password: str = Field(min_length=8)
    role: Role
    
    student: StudentCreateDTO | None = None
    teacher: TeacherCreateDTO | None = None

    @model_validator(mode="after")
    def validate_profile(self):
        """Validate that the profile matches the user's role."""

        if self.role == Role.ADMIN:
            if self.student is not None or self.teacher is not None:
                raise ValueError(
                    "Los administradores no pueden tener perfiles de alumno o maestro."
                )

        elif self.role == Role.STUDENT:
            if self.student is None or self.teacher is not None:
                raise ValueError(
                    "Los alumnos deben tener únicamente un perfil de alumno."
                )

        elif self.role == Role.TEACHER:
            if self.teacher is None or self.student is not None:
                raise ValueError(
                    "Los maestros deben tener únicamente un perfil de maestro."
                )

        return self

class UserUpdateDTO(BaseModel):
    """DTO for updating general user information."""

    email: EmailStr | None = None
    name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name_paternal: str | None = Field(default=None, min_length=1, max_length=100)
    last_name_maternal: str | None = Field(default=None, max_length=100)
    profile_picture_url: str | None = Field(default=None, max_length=500)

    student: StudentUpdateDTO | None = None
    teacher: TeacherUpdateDTO | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_for_required_fields(cls, data):
        """Reject null values for fields that cannot be cleared."""

        if isinstance(data, dict):
            for field in ("email", "name", "last_name_paternal"):
                if field in data and data[field] is None:
                    raise ValueError(f"El campo {field} no puede ser nulo.")

        return data

class UserResponseDTO(BaseModel):
    """DTO for returning user information and its associated profile."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    email: EmailStr
    name: str
    last_name_paternal: str
    last_name_maternal: str | None
    profile_picture_url: str | None
    role: Role

    student: StudentResponseDTO | None = None
    teacher: TeacherResponseDTO | None = None

class UserFilterDTO(BaseModel):
    """DTO for filtering and paginating users."""

    full_name: str | None = Field(default=None, max_length=255)

    email: str | None = Field(default=None, max_length=255)

    role: Role | None = None

    control_number: str | None = Field(default=None, max_length=20)
    fingerprint_number: str | None = Field(default=None, max_length=50)

    career: list[str] | None = None
    academy: list[str] | None = None

    semester: int | None = Field(default=None, gt=0)

    page: int = Field(default=1, ge=1)
    per_page: Annotated[
        Literal[10, 20, 50, 100],
        BeforeValidator(int)
    ] = 10
    
class UserTableResponseDTO(BaseModel):
    """DTO for displaying user information in the administration table."""

    id: int
    full_name: str
    email: EmailStr
    role: Role
    profile_number: str | None = None
    academic_unit: str | None = None
    semester: int | None = None
    
class UserPaginatedResponseDTO(BaseModel):
    """DTO for returning paginated user results."""

    items: list[UserTableResponseDTO]
    page: int
    per_page: int
    total: int
    pages: int
    has_prev: bool
    has_next: bool