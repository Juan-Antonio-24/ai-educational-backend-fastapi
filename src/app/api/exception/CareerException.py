from fastapi import HTTPException, status

def career_already_exists(name: str) -> HTTPException:
    """Create an HTTP exception when a career name already exists."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"La carrera '{name}' ya existe."
    )

def career_not_found() -> HTTPException:
    """Create an HTTP exception when a career is not found."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="La carrera solicitada no existe."
    )

def careers_not_allowed_for_common_core() -> HTTPException:
    """Return an exception when careers are assigned to a common core subject."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Las asignaturas de tronco común no deben tener carreras asociadas."
    )

def careers_required() -> HTTPException:
    """Return an exception when a non-common core subject has no careers."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Debe seleccionar al menos una carrera para esta asignatura."
    )