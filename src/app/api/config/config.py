from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # JWT
    JWT_SECRET: str
    JWT_ALG: str
    JWT_EXPIRES_MIN: int

    # Frontend
    FRONTEND_URL: str
    
    # Mail service
    RESEND_API_KEY: str
    EMAIL_FROM: str
    FRONTEND_URL: str

    # Pydantic Settings Configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()