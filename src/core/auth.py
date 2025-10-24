"""OAuth2 Authentication and Authorization"""
import os
import secrets
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.db_models import UserDB, OAuthTokenDB, RoleDB, ToolDB
from ..models.auth import TokenData
from ..core.database import get_db


security = HTTPBearer()
TOKEN_EXPIRE_HOURS = int(os.getenv("TOKEN_EXPIRE_HOURS", "24"))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """Hash password"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def create_access_token() -> tuple[str, datetime]:
    """Create new access token"""
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS)
    return token, expires_at


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> TokenData:
    """Get current authenticated user from token"""
    token = credentials.credentials

    result = await db.execute(
        select(OAuthTokenDB, UserDB)
        .join(UserDB, OAuthTokenDB.user_id == UserDB.id)
        .where(OAuthTokenDB.token == token)
    )
    token_user = result.first()

    if not token_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    token_db, user_db = token_user

    if token_db.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )

    if not user_db.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )

    result = await db.execute(
        select(RoleDB.name)
        .join(UserDB.roles)
        .where(UserDB.id == user_db.id)
    )
    roles = [row[0] for row in result.fetchall()]

    return TokenData(
        user_id=user_db.id,
        username=user_db.username,
        roles=roles,
    )


async def check_tool_permission(
    tool_name: str,
    user: TokenData,
    db: AsyncSession,
) -> bool:
    """Check if user has permission to use tool"""
    result = await db.execute(
        select(ToolDB)
        .join(ToolDB.roles)
        .join(RoleDB.users)
        .where(UserDB.id == user.user_id)
        .where(ToolDB.name == tool_name)
    )

    tool = result.scalar_one_or_none()
    return tool is not None
