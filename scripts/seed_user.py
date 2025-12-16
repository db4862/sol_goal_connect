#!/usr/bin/env python3
"""
Seed Script for Goalconnect VPP Login System.

Creates a test user for demonstration and testing purposes.

Usage:
    uv run python scripts/seed_user.py

Default Test User:
    Email: test@goalconnect.energy
    Password: password123
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.core.database import engine, Base, AsyncSessionFactory
from app.core.security import get_password_hash
from app.models.user import User


async def create_test_user():
    """Creates a test user if it doesn't exist."""
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Check if user exists
    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(User).where(User.email == "test@goalconnect.energy")
        )
        existing_user = result.scalars().first()
        
        if existing_user:
            print("✅ テストユーザーは既に存在します")
            print(f"   Email: test@goalconnect.energy")
            return
        
        # Create new user
        test_user = User(
            email="test@goalconnect.energy",
            password_hash=get_password_hash("password123"),
            is_active=True
        )
        
        session.add(test_user)
        await session.commit()
        
        print("✅ テストユーザーを作成しました")
        print(f"   Email: test@goalconnect.energy")
        print(f"   Password: password123")
        print()
        print("⚠️  本番環境では必ずこのユーザーを削除してください")


async def main():
    print()
    print("=" * 50)
    print("Goalconnect VPP - テストユーザー作成")
    print("=" * 50)
    print()
    
    await create_test_user()
    
    print()
    print("=" * 50)
    print()


if __name__ == "__main__":
    asyncio.run(main())

