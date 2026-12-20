from pydantic import BaseModel, ConfigDict, Field

class ModalityCreateDTO(BaseModel):
    """Input DTO for creating a modality."""
    name: str = Field(min_length=3, max_length=100)

class ModalityUpdateDTO(BaseModel):
    """Input DTO for updating a modality."""
    name: str = Field(min_length=3, max_length=100)

class ModalityResponseDTO(BaseModel):
    """Output DTO containing modality information."""
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
