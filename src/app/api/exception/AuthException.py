from fastapi import HTTPException, status

def credentials_exception() -> HTTPException:
    """Return an exception for missing or invalid authentication credentials."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autenticado.",
        headers={"WWW-Authenticate": "Bearer"}
    )

def expired_token_exception() -> HTTPException:
    """Return an exception for an expired access token."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="El token ha expirado.",
        headers={"WWW-Authenticate": "Bearer"}
    )

def invalid_credentials_exception() -> HTTPException:
    """Return an exception for invalid login credentials."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales inválidas.",
        headers={"WWW-Authenticate": "Bearer"}
    )

def forbidden_exception() -> HTTPException:
    """Return an exception for insufficient user permissions."""
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="No tienes permisos suficientes."
    )
    
def invalid_reset_token_exception() -> HTTPException:
    """Return an exception for an invalid or expired password reset token."""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El token de recuperación es inválido o ha expirado."
    )
    
def invalid_new_password_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="La nueva contraseña debe ser diferente a la actual."
    )