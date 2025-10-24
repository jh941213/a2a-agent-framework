"""Authentication and Authorization Models"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class User(BaseModel):
    """User model"""
    id: Optional[int] = None
    username: str
    email: EmailStr
    password_hash: Optional[str] = None
    created_at: Optional[datetime] = None
    is_active: bool = True


class Role(BaseModel):
    """Role model"""
    id: Optional[int] = None
    name: str
    description: str


class Tool(BaseModel):
    """Tool model"""
    id: Optional[int] = None
    name: str
    description: str
    endpoint: str


class TokenData(BaseModel):
    """OAuth token data"""
    user_id: int
    username: str
    roles: List[str]


class LoginRequest(BaseModel):
    """Login request"""
    username: str
    password: str


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class ToolRequest(BaseModel):
    """Tool execution request"""
    tool_name: str
    parameters: dict = Field(default_factory=dict)


class ToolResponse(BaseModel):
    """Tool execution response"""
    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None
