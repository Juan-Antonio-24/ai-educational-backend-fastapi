from fastapi import HTTPException, status

def email_already_exists() -> HTTPException:
    """Return an exception when the email is already registered."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El correo electrónico ya está registrado."
    )

def control_number_already_exists() -> HTTPException:
    """Return an exception when the control number is already registered."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El número de control ya está registrado."
    )

def fingerprint_number_already_exists() -> HTTPException:
    """Return an exception when the fingerprint number is already registered."""
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="El número de huella ya está registrado."
    )
    
def user_not_found() -> HTTPException:
    """Return an exception when the user does not exist."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="El usuario no fue encontrado."
    )
    
def profile_not_allowed_for_role() -> HTTPException:
    """Return an exception when a profile does not match the user's role."""
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="El perfil enviado no corresponde al rol del usuario."
    )
    
def student_profile_not_found() -> HTTPException:
    """Return an exception when the student profile does not exist."""
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="El perfil de alumno no fue encontrado."
    )
    
def teacher_profile_not_found() -> HTTPException:
    return HTTPException(
        status_code=404,
        detail="El perfil de maestro no fue encontrado."
    )
