from typing import Annotated, Literal
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator
from app.api.dto.CareerDTO import CareerResponseDTO
from app.api.dto.UnitDTO import UnitCreateDTO, UnitResponseDTO, UnitUpdateDTO

class SubjectCreateDTO(BaseModel):
    """DTO for creating an academic subject."""

    name: str = Field(min_length=1, max_length=255)
    code: str = Field(min_length=1, max_length=10)

    characterization: str = Field(min_length=1)
    didactic_intention: str = Field(min_length=1)

    is_common_core: bool = False

    practice_hours: int = Field(default=0, ge=0)
    theory_hours: int = Field(default=0, ge=0)

    career_ids: list[int] = Field(default_factory=list)
    
    units: list[UnitCreateDTO] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_careers(self):
        """Validate career associations according to the subject type."""

        if self.is_common_core and self.career_ids:
            raise ValueError(
                "Las asignaturas de tronco común no deben tener carreras asociadas."
            )

        if not self.is_common_core and not self.career_ids:
            raise ValueError(
                "Debe seleccionar al menos una carrera para una asignatura que no sea de tronco común."
            )

        if len(self.career_ids) != len(set(self.career_ids)):
            raise ValueError("No se permiten carreras duplicadas.")

        return self
    
class SubjectUpdateDTO(BaseModel):
    """DTO for updating an academic subject."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    code: str | None = Field(default=None, min_length=1, max_length=10)

    characterization: str | None = Field(default=None, min_length=1)
    didactic_intention: str | None = Field(default=None, min_length=1)

    is_common_core: bool | None = None

    practice_hours: int | None = Field(default=None, ge=0)
    theory_hours: int | None = Field(default=None, ge=0)

    career_ids: list[int] | None = None

    units: list[UnitCreateDTO | UnitUpdateDTO] | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_for_required_fields(cls, data):
        """Reject null values for fields that cannot be cleared."""

        if isinstance(data, dict):
            required_fields = (
                "name",
                "code",
                "characterization",
                "didactic_intention",
                "is_common_core",
                "practice_hours",
                "theory_hours",
                "career_ids",
                "units"
            )

            for field in required_fields:
                if field in data and data[field] is None:
                    raise ValueError(f"El campo {field} no puede ser nulo.")

        return data
    
class SubjectResponseDTO(BaseModel):
    """DTO for returning academic subject information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str

    characterization: str
    didactic_intention: str

    is_common_core: bool

    practice_hours: int
    theory_hours: int
    total_hours: int

    careers: list[CareerResponseDTO] = Field(default_factory=list)
    units: list[UnitResponseDTO] = Field(default_factory=list)

class SubjectFilterDTO(BaseModel):
    """DTO for filtering and paginating academic subjects."""

    name: str | None = Field(default=None, max_length=255)

    code: str | None = Field(default=None, max_length=10)

    theory_hours: int | None = Field(default=None, ge=0)

    practice_hours: int | None = Field(default=None, ge=0)

    total_hours: int | None = Field(default=None, ge=0)

    career: list[int] | None = None

    is_common_core: bool | None = None

    page: int = Field(default=1, ge=1)

    per_page: Annotated[
        Literal[10, 20, 50, 100],
        BeforeValidator(int)
    ] = 10
    
class SubjectTableResponseDTO(BaseModel):
    """DTO for displaying academic subject information in a table."""

    id: int
    name: str
    code: str

    theory_hours: int
    practice_hours: int
    total_hours: int

    is_common_core: bool

    careers: list[str] = Field(default_factory=list)
    
class SubjectPaginatedResponseDTO(BaseModel):
    """DTO for returning paginated academic subject results."""

    items: list[SubjectTableResponseDTO]

    page: int
    per_page: int

    total: int
    pages: int

    has_prev: bool
    has_next: bool