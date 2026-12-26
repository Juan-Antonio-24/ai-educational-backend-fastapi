from typing import Annotated, Literal
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator
from app.api.model.InformationSourceType import InformationSourceType

class InformationSourceCreateDTO(BaseModel):
    """DTO for creating an information source."""

    source: str = Field(min_length=1)
    type: InformationSourceType

class InformationSourceUpdateDTO(BaseModel):
    """DTO for updating an information source."""

    source: str | None = Field(default=None, min_length=1)
    type: InformationSourceType | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_for_required_fields(cls, data):
        if isinstance(data, dict):
            required_fields = ("source", "type")

            for field in required_fields:
                if field in data and data[field] is None:
                    raise ValueError(f"El campo {field} no puede ser nulo.")

        return data

class InformationSourceResponseDTO(BaseModel):
    """DTO for returning information source information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    type: InformationSourceType

class InformationSourceFilterDTO(BaseModel):
    """DTO for filtering and paginating information sources."""

    source: str | None = None
    type: InformationSourceType | None = None
    page: int = Field(default=1, ge=1)
    per_page: Annotated[
        Literal[10, 20, 50, 100],
        BeforeValidator(int)
    ] = 10


class InformationSourceTableResponseDTO(BaseModel):
    """DTO for displaying information sources in a table."""
    
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    type: InformationSourceType

class InformationSourcePaginatedResponseDTO(BaseModel):
    """DTO for returning paginated information sources."""

    items: list[InformationSourceTableResponseDTO]
    page: int
    per_page: int
    total: int
    pages: int
    has_prev: bool
    has_next: bool