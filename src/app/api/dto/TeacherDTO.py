from pydantic import BaseModel, ConfigDict, Field
from app.api.dto.CareerDTO import CareerResponseDTO

class TeacherCreateDTO(BaseModel):
    """DTO for creating a teacher profile."""

    fingerprint_number: str = Field(min_length=1, max_length=50)
    academy_id: int = Field(gt=0)

class TeacherUpdateDTO(BaseModel):
    """DTO for updating a teacher profile."""

    fingerprint_number: str | None = Field(default=None, min_length=1, max_length=50)
    academy_id: int | None = Field(default=None, gt=0)

class TeacherResponseDTO(BaseModel):
    """DTO for returning teacher profile information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    fingerprint_number: str
    academy: CareerResponseDTO
