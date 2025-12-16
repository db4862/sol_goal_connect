"""
Configuration Settings for Goalconnect VPP Login System.

Security Notes:
- SECRET_KEY must be changed in production
- Use environment variables or .env file for sensitive values
- CSRF secret must be different from JWT secret
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Main application settings.
    
    Values can be overridden via environment variables or .env file.
    """
    # JWT Configuration
    SECRET_KEY: str = "CHANGE_THIS_IN_PRODUCTION_TO_A_LONG_RANDOM_STRING_64_CHARS_MIN"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Cookie Configuration
    COOKIE_SAMESITE: str = "lax"
    COOKIE_SECURE: bool = False  # Set to True in production (requires HTTPS)
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=True
    )


class CsrfSettings(BaseSettings):
    """
    CSRF Protection settings for fastapi-csrf-protect.
    
    The CSRF secret MUST be different from the JWT secret.
    token_location='body' allows CSRF tokens in form data (standard HTML forms).
    """
    secret_key: str = "CSRF_SECRET_MUST_BE_DISTINCT_FROM_APP_SECRET_CHANGE_ME"
    cookie_samesite: str = "lax"
    cookie_secure: bool = False  # Set to True in production
    cookie_httponly: bool = True
    token_location: str = "body"  # Accept CSRF token in form body
    token_key: str = "csrf_token"  # Form field name for CSRF token
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


# Singleton instances
settings = Settings()
