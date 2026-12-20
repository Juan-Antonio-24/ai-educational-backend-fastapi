from pydantic import BaseModel, ConfigDict, Field

class CareerCreateDTO(BaseModel):
    """Input DTO for creating a career."""
    name: str = Field(min_length=3, max_length=255)

class CareerUpdateDTO(BaseModel):
    """Input DTO for updating a career."""
    name: str = Field(min_length=3, max_length=255)

class CareerResponseDTO(BaseModel):
    """Output DTO containing career information."""
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
