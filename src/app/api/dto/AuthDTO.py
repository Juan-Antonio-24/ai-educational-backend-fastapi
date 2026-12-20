from pydantic import BaseModel, EmailStr, Field
from app.api.dto.UserDTO import UserResponseDTO

class LoginDTO(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class TokenResponseDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponseDTO
    
class ForgotPasswordDTO(BaseModel):
    email: EmailStr

class ResetPasswordDTO(BaseModel):
    token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)

class MessageResponseDTO(BaseModel):
    message: str
    
class ChangePasswordDTO(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)