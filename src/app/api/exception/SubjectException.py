from fastapi import HTTPException, status

def subject_not_found() -> HTTPException:
    """Return an exception when an academic subject does not exist."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Asignatura no encontrada."
    )

def subject_code_already_exists() -> HTTPException:
    """Return an exception when an academic subject code is already registered."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El código de la asignatura ya está registrado."
    )