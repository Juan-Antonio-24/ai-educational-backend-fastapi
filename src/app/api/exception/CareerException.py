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