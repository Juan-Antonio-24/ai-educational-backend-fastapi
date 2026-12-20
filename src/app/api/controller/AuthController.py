from fastapi import APIRouter, Depends
from app.api.config.dependencies import get_auth_service, get_user_service
from app.api.config.security import get_current_user
from app.api.dto.AuthDTO import ChangePasswordDTO, ForgotPasswordDTO, LoginDTO, MessageResponseDTO, ResetPasswordDTO, TokenResponseDTO
from app.api.dto.UserDTO import UserResponseDTO
from app.api.model.User import User
from app.api.service.AuthService import AuthService
from app.api.service.UserService import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponseDTO)
def login(data: LoginDTO, auth_service: AuthService = Depends(get_auth_service)) -> TokenResponseDTO:
    """Authenticate a user and return an access token."""

    return auth_service.login(data)

@router.get("/me", response_model=UserResponseDTO)
def get_me(user: User = Depends(get_current_user), user_service: UserService = Depends(get_user_service)) -> UserResponseDTO:
    """Retrieve the authenticated user's complete profile."""

    return user_service.get_by_id(user.id)

@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordDTO, auth_service: AuthService = Depends(get_auth_service)) -> MessageResponseDTO:
    """Request a password recovery email."""

    auth_service.request_password_reset(data.email)

    return MessageResponseDTO(
        message="Si el correo está registrado, recibirás instrucciones para recuperar tu contraseña."
    )

@router.post("/reset-password")
def reset_password(data: ResetPasswordDTO, auth_service: AuthService = Depends(get_auth_service)) -> MessageResponseDTO:
    """Reset a user's password using a recovery token."""

    auth_service.reset_password(
        data.token,
        data.new_password
    )

    return MessageResponseDTO(
        message="Tu contraseña se ha restablecido correctamente."
    )
    
@router.patch("/change-password", response_model=MessageResponseDTO)
def change_password(data: ChangePasswordDTO, user: User = Depends(get_current_user), auth_service: AuthService = Depends(get_auth_service)) -> MessageResponseDTO:
    """Change the authenticated user's password."""

    auth_service.change_password(
        user.id,
        data
    )

    return MessageResponseDTO(
        message="Tu contraseña se ha actualizado correctamente."
    )