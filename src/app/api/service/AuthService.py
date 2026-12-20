from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.api.config.security import create_access_token, generate_reset_token, hash_password, hash_reset_token, verify_password
from app.api.dto.AuthDTO import ChangePasswordDTO, LoginDTO, TokenResponseDTO
from app.api.dto.UserDTO import UserResponseDTO
from app.api.exception.AuthException import invalid_credentials_exception, invalid_new_password_exception, invalid_reset_token_exception
from app.api.exception.UserException import user_not_found
from app.api.model.PasswordResetToken import PasswordResetToken
from app.api.repository.PasswordResetTokenRepository import PasswordResetTokenRepository
from app.api.repository.UserRepository import UserRepository
from app.api.service.EmailService import EmailService

class AuthService:
    """Service responsible for user authentication."""
    
    def __init__(self, db: Session, user_repository: UserRepository, password_reset_token_repository: PasswordResetTokenRepository, email_service: EmailService):
        self.db = db
        self.user_repository = user_repository
        self.password_reset_token_repository = password_reset_token_repository
        self.email_service = email_service

    def login(self, data: LoginDTO) -> TokenResponseDTO:
        """Authenticate a user and generate an access token."""

        email = data.email.strip().lower()
        user = self.user_repository.get_by_email(email)
        
        if user is None or not verify_password(data.password, user.hashed_password):
            raise invalid_credentials_exception()
        
        token = create_access_token(sub=str(user.id))
        
        return TokenResponseDTO(
            access_token=token,
            user=UserResponseDTO.model_validate(user)
        )
        
    def change_password(self, user_id: int, data: ChangePasswordDTO) -> None:
        """Change a user's password after verifying the current password."""

        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise user_not_found()

        if not verify_password(data.current_password, user.hashed_password):
            raise invalid_credentials_exception()

        if verify_password(data.new_password, user.hashed_password):
            raise invalid_new_password_exception()

        user.hashed_password = hash_password(data.new_password)

        try:
            self.user_repository.update(user)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
    
    def request_password_reset(self, email: str) -> None:
        """Generate and store a password reset token."""

        email = email.strip().lower()

        user = self.user_repository.get_by_email(email)

        if user is None:
            return

        token = generate_reset_token()
        token_hash = hash_reset_token(token)

        expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)

        reset_token = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at
        )

        try:
            self.password_reset_token_repository.create(reset_token)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        try:
            self.email_service.send_password_reset_email(
                email=user.email,
                token=token
            )
        except Exception:
            try:
                self.password_reset_token_repository.delete(reset_token)
                self.db.commit()
            except Exception:
                self.db.rollback()

            raise

    def reset_password(self, token: str, new_password: str) -> None:
        """Reset a user's password using a valid recovery token."""

        token_hash = hash_reset_token(token)

        reset_token = self.password_reset_token_repository.get_by_token_hash(token_hash)

        if reset_token is None:
            raise invalid_reset_token_exception()

        if reset_token.used_at is not None:
            raise invalid_reset_token_exception()

        if reset_token.expires_at <= datetime.now(timezone.utc):
            raise invalid_reset_token_exception()

        user = self.user_repository.get_by_id(reset_token.user_id)

        if user is None:
            raise invalid_reset_token_exception()

        user.hashed_password = hash_password(new_password)
        reset_token.used_at = datetime.now(timezone.utc)

        try:
            self.user_repository.update(user)
            self.password_reset_token_repository.update(reset_token)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise