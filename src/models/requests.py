"""Request DTOs"""
from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    """에이전트 쿼리 요청"""
    query: str = Field(..., description="사용자 질문")
    conversation_id: Optional[str] = Field(None, description="대화 ID (멀티턴)")


class OrchestrationRequest(BaseModel):
    """오케스트레이션 요청"""
    query: str = Field(..., description="사용자 질문")
    conversation_id: Optional[str] = Field(None, description="대화 ID")
    require_all: bool = Field(False, description="모든 에이전트 필수 여부")


class AgentRegistration(BaseModel):
    """에이전트 등록 정보"""
    name: str = Field(..., description="에이전트 이름")
    description: str = Field(..., description="에이전트 설명")
    capabilities: list[str] = Field(..., description="에이전트 역량")
    url: str = Field(..., description="에이전트 서비스 URL")
