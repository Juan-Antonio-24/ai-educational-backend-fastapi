from enum import Enum

class Role(str, Enum):
    """Enumeration of application user roles."""

    ADMIN = "ADMIN"
    TEACHER = "TEACHER"
    STUDENT = "STUDENT"

ALL_ROLES = (Role.ADMIN, Role.TEACHER, Role.STUDENT)