"""API Gateway with OAuth2 Authentication"""
from fastapi import FastAPI, HTTPException, Depends, status
from contextlib import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn

from ..core.database import get_db, init_db
from ..core.auth import (
    get_current_user,
    verify_password,
    get_password_hash,
    create_access_token,
)
from ..models.db_models import UserDB, OAuthTokenDB
from ..models.auth import LoginRequest, TokenResponse, TokenData
from ..models.responses import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    await init_db()
    print("[APIGateway] Database initialized")
    yield


app = FastAPI(
    title="API Gateway",
    description="OAuth2 Authentication Gateway",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="api-gateway")


@app.post("/auth/login")
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """User login and token generation"""
    result = await db.execute(
        select(UserDB).where(UserDB.username == request.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    token, expires_at = create_access_token()

    oauth_token = OAuthTokenDB(
        token=token,
        user_id=user.id,
        expires_at=expires_at,
    )
    db.add(oauth_token)
    await db.commit()

    expire_seconds = int((expires_at - oauth_token.created_at).total_seconds())

    return TokenResponse(
        access_token=token,
        expires_in=expire_seconds,
    )


@app.post("/auth/logout")
async def logout(
    user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Logout and invalidate token"""
    from fastapi.security import HTTPBearer
    from fastapi import Request

    result = await db.execute(
        select(OAuthTokenDB).where(OAuthTokenDB.user_id == user.user_id)
    )
    tokens = result.scalars().all()

    for token in tokens:
        await db.delete(token)

    await db.commit()

    return {"message": "Logged out successfully"}


@app.get("/auth/me")
async def get_current_user_info(
    user: TokenData = Depends(get_current_user),
) -> dict:
    """Get current user information"""
    return {
        "user_id": user.user_id,
        "username": user.username,
        "roles": user.roles,
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8100)
