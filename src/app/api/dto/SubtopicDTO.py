from pydantic import BaseModel, ConfigDict, Field, model_validator

class SubtopicCreateDTO(BaseModel):
    """DTO for creating an academic subtopic."""

    number: str = Field(min_length=1, max_length=20)
    title: str = Field(min_length=1, max_length=255)

class SubtopicUpdateDTO(BaseModel):
    """DTO for updating an academic subtopic."""

    id: int = Field(gt=0)

    number: str | None = Field(default=None, min_length=1, max_length=20)
    title: str | None = Field(default=None, min_length=1, max_length=255)

    @model_validator(mode="before")
    @classmethod
    def reject_null_for_required_fields(cls, data):
        """Reject null values for fields that cannot be cleared."""

        if isinstance(data, dict):
            required_fields = ("id", "number", "title")

            for field in required_fields:
                if field in data and data[field] is None:
                    raise ValueError(f"El campo {field} no puede ser nulo.")

        return data

class SubtopicResponseDTO(BaseModel):
    """DTO for returning academic subtopic information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    number: str
    title: str
    unit_id: int