from fastapi import HTTPException, status

def information_source_already_exists() -> HTTPException:
    """Return an exception indicating that the information source already exists."""
    
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Ya existe una fuente de información con el mismo texto y tipo."
    )
    
def information_source_not_found() -> HTTPException:
    """Return an exception indicating that the information source was not found."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Una o más fuentes de información no existen."
    )
    
def information_source_invalid() -> HTTPException:
    """Return an exception indicating that the information source is invalid."""
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="El texto de la fuente de información no puede estar vacío."
    )