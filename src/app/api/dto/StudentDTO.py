from pydantic import BaseModel, ConfigDict, Field
from app.api.dto.CareerDTO import CareerResponseDTO
from app.api.dto.ModalityDTO import ModalityResponseDTO

class StudentCreateDTO(BaseModel):
    """DTO for creating a student profile."""

    control_number: str = Field(min_length=1, max_length=20)
    semester: int = Field(gt=0)
    career_id: int = Field(gt=0)
    modality_id: int = Field(gt=0)

class StudentUpdateDTO(BaseModel):
    """DTO for updating a student profile."""

    control_number: str | None = Field(default=None, min_length=1, max_length=20)
    semester: int | None = Field(default=None, gt=0)
    career_id: int | None = Field(default=None, gt=0)
    modality_id: int | None = Field(default=None, gt=0)

class StudentResponseDTO(BaseModel):
    """DTO for returning student profile information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    control_number: str
    semester: int
    career: CareerResponseDTO
    modality: ModalityResponseDTO
