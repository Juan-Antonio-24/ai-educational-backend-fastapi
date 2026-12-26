from fastapi import HTTPException, status

def duplicate_unit_ids() -> HTTPException:
    """Return an exception when duplicate unit IDs are submitted."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="No se permiten IDs de unidad duplicados."
    )


def unit_not_found() -> HTTPException:
    """Return an exception when a unit does not exist or does not belong to the subject."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="La unidad no existe o no pertenece a esta asignatura."
    )


def unit_number_already_exists() -> HTTPException:
    """Return an exception when a unit number is already assigned to another unit in the subject."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Ya existe una unidad con ese número en la asignatura."
    )