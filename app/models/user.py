"""
User Model for Goalconnect VPP Authentication System.

Security Notes:
- password_hash stores Argon2id hashes (never plain text)
- email is indexed for fast lookups during authentication
- is_active enables soft-delete without losing audit trail
"""
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean

from app.core.database import Base


class User(Base):
    """
    Goalconnect User Model.
    
    Represents a prosumer (producer + consumer) in the VPP network.
    Each user can have energy assets registered under their account.
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )
    
    # Argon2id hash string (includes salt and parameters)
    # Example: $argon2id$v=19$m=65536,t=3,p=4$...
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Soft-delete flag - allows deactivation without data loss
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', active={self.is_active})>"
