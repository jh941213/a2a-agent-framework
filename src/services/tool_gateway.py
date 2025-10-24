"""Tool Gateway Service with RBAC"""
from fastapi import FastAPI, HTTPException, Depends, status
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn

from ..core.database import get_db, init_db
from ..core.auth import get_current_user, check_tool_permission
from ..models.auth import TokenData, ToolRequest, ToolResponse
from ..models.responses import HealthResponse
from ..core.tools import get_current_time


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    await init_db()
    print("[ToolGateway] Database initialized")
    yield


app = FastAPI(
    title="Tool Gateway",
    description="RBAC-based Tool Execution Gateway",
    lifespan=lifespan,
)


TOOL_REGISTRY = {
    "get_current_time": get_current_time,
}


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="tool-gateway")


@app.post("/tools/execute")
async def execute_tool(
    request: ToolRequest,
    user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ToolResponse:
    """Execute tool with permission check"""
    has_permission = await check_tool_permission(
        tool_name=request.tool_name,
        user=user,
        db=db,
    )

    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User {user.username} does not have permission to use {request.tool_name}",
        )

    tool_func = TOOL_REGISTRY.get(request.tool_name)
    if not tool_func:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tool {request.tool_name} not found",
        )

    try:
        result = await tool_func(**request.parameters)
        return ToolResponse(success=True, result={"output": result})
    except Exception as e:
        return ToolResponse(success=False, error=str(e))


@app.get("/tools")
async def list_tools(
    user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """List tools available to current user"""
    from sqlalchemy import select
    from ..models.db_models import ToolDB, UserDB, RoleDB

    result = await db.execute(
        select(ToolDB)
        .join(ToolDB.roles)
        .join(RoleDB.users)
        .where(UserDB.id == user.user_id)
        .distinct()
    )

    tools = result.scalars().all()

    return {
        "user": user.username,
        "roles": user.roles,
        "tools": [
            {
                "name": tool.name,
                "description": tool.description,
                "endpoint": tool.endpoint,
            }
            for tool in tools
        ],
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8200)
