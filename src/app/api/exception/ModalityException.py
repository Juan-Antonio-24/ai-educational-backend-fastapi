from fastapi import HTTPException, status

def modality_already_exists(name: str) -> HTTPException:
    """Create an HTTP exception when a modality name already exists."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=f"La modalidad '{name}' ya existe."
    )
    
def modality_not_found() -> HTTPException:
    """Create an HTTP exception when a modality is not found."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="La modalidad solicitada no existe."
    )