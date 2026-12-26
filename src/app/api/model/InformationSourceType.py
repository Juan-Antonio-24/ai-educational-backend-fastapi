from enum import Enum

class InformationSourceType(str, Enum):
    """Enumeration representing information source types."""

    PRINTED = "PRINTED"
    DIGITAL = "DIGITAL"