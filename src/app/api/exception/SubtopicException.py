from fastapi import HTTPException, status

def duplicate_subtopic_ids() -> HTTPException:
    """Return an exception when duplicate subtopic IDs are submitted."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="No se permiten IDs de subtemas duplicados."
    )


def subtopic_not_found() -> HTTPException:
    """Return an exception when a subtopic does not exist or does not belong to the unit."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="El subtema no existe o no pertenece a esta unidad."
    )


def subtopic_number_already_exists() -> HTTPException:
    """Return an exception when a subtopic number is already assigned to another subtopic in the unit."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Ya existe un subtema con ese número en la unidad."
    )