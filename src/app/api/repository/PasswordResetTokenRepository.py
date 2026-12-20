from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.model import PasswordResetToken

class PasswordResetTokenRepository:
    """Repository for managing password reset tokens."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, data: PasswordResetToken) -> PasswordResetToken:
        """Create a password reset token."""
        
        self.db.add(data)
        self.db.flush()
        self.db.refresh(data)

        return data

    def get_by_token_hash(self, token_hash: str) -> PasswordResetToken | None:
        """Get a password reset token by its hash."""
        
        statement = select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash
        )

        return self.db.scalar(statement)

    def update(self, token: PasswordResetToken) -> PasswordResetToken:
        """Update a password reset token."""
        
        self.db.flush()
        return token

    def delete(self, token: PasswordResetToken) -> None:
        """Delete a password reset token."""
        
        self.db.delete(token)