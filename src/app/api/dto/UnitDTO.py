from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.api.dto.InformationSourceDTO import InformationSourceResponseDTO
from app.api.dto.SubtopicDTO import SubtopicCreateDTO, SubtopicResponseDTO, SubtopicUpdateDTO

class UnitCreateDTO(BaseModel):
    """DTO for creating an academic unit."""

    number: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=255)
    generic_competences: str = Field(min_length=1)
    subtopics: list[SubtopicCreateDTO] = Field(default_factory=list)
    information_source_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_information_source_ids(self):
        """Reject duplicate information source IDs."""
        if len(self.information_source_ids) != len(set(self.information_source_ids)):
            raise ValueError("No se permiten fuentes de información duplicadas.")

        return self
    
class UnitUpdateDTO(BaseModel):
    """DTO for updating an existing academic unit."""

    id: int = Field(gt=0)
    number: int | None = Field(default=None, ge=1)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    generic_competences: str | None = Field(default=None, min_length=1)
    subtopics: list[SubtopicCreateDTO | SubtopicUpdateDTO] | None = None
    information_source_ids: list[int] | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_for_required_fields(cls, data):
        """Reject null values for fields that cannot be cleared."""
        if isinstance(data, dict):
            required_fields = (
                "id",
                "number",
                "name",
                "generic_competences",
                "subtopics",
                "information_source_ids",
            )
            for field in required_fields:
                if field in data and data[field] is None:
                    raise ValueError(f"El campo {field} no puede ser nulo.")
        return data
    
    @model_validator(mode="after")
    def validate_information_source_ids(self):
        """Reject duplicate information source IDs."""
        if self.information_source_ids is not None:
            if len(self.information_source_ids) != len(set(self.information_source_ids)):
                raise ValueError("No se permiten fuentes de información duplicadas.")

        return self
    
class UnitResponseDTO(BaseModel):
    """DTO for returning academic unit information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    number: int
    name: str
    generic_competences: str
    subject_id: int
    subtopics: list[SubtopicResponseDTO] = Field(default_factory=list)
    information_sources: list[InformationSourceResponseDTO] = Field(default_factory=list)