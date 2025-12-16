from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from pwdlib import PasswordHash
from app.core.config import settings

# Initialize pwdlib with the recommended Argon2 configuration.
# The.recommended() method automatically selects secure parameters for
# memory cost, time cost, and parallelism based on current hardware capabilities.
password_hash = PasswordHash.recommended()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain text password against the stored Argon2 hash.
    
    Args:
        plain_password (str): The password provided by the user.
        hashed_password (str): The hash stored in the database.
        
    Returns:
        bool: True if the password matches, False otherwise.
    """
    # pwdlib handles the salt extraction and hash re-computation internally.
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    Generates a secure Argon2id hash for the provided password.
    
    Args:
        password (str): The plain text password to hash.
        
    Returns:
        str: The resulting Argon2id hash string.
    """
    return password_hash.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Creates a signed JWT (JSON Web Token).

    The token contains claims about the user (e.g., email) and an expiration time.
    It is signed using HS256 (HMAC with SHA-256) and a secret key.
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Default expiration: 30 minutes.
        # Short lifetimes are preferred for critical infrastructure to limit
        # the window of opportunity if a token is stolen.
        expire = datetime.now(timezone.utc) + timedelta(minutes=30)

    to_encode.update({"exp": expire})

    # The SECRET_KEY must be kept secure and loaded from environment variables.
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt
