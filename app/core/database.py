"""
Database Configuration for Goalconnect VPP Login System.

This module configures SQLAlchemy's async engine for SQLite.
SQLite is chosen for zero-config deployment and easy reviewer testing.
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator

# Use an env variable in production (os.getenv("DATABASE_URL"))
# SQLite is used for simplicity - file-based, no server required
DATABASE_URL = "sqlite+aiosqlite:///./goalconnect.db"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,  # SQL logging for development (disable in production)
    future=True
)

AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.
    All models must inherit from this single Base to ensure
    proper table registration with metadata.create_all().
    """
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency injection for database sessions.
    
    Yields an async session that is automatically closed
    after the request is complete.
    
    Usage:
        @router.post("/login")
        async def login(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
