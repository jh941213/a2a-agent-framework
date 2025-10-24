"""Response DTOs"""
from pydantic import BaseModel, Field
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from ..models.agent_card import AgentResponse


class QueryResponse(BaseModel):
    """에이전트 응답"""
    agent: str = Field(..., description="응답 에이전트")
    response: str = Field(..., description="응답 내용")
    conversation_id: Optional[str] = Field(None, description="대화 ID")


class OrchestrationResponse(BaseModel):
    """오케스트레이션 응답"""
    query: str = Field(..., description="원본 질문")
    selected_agents: List[str] = Field(..., description="선택된 에이전트")
    responses: List = Field(..., description="에이전트 응답들")  # AgentResponse 리스트
    conversation_id: Optional[str] = Field(None, description="대화 ID")


class AgentInfo(BaseModel):
    """에이전트 정보"""
    name: str
    description: str
    capabilities: list[str]
    url: str


class HealthResponse(BaseModel):
    """헬스 체크 응답"""
    status: str = "healthy"
    service: str
