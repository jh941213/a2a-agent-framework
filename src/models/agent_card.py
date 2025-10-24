"""
A2A Agent Card Models
Google A2A Protocol 스펙 기반
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any
from enum import Enum


class CapabilityType(str, Enum):
    """에이전트 기능 타입"""
    STREAMING = "streaming"
    PUSH_NOTIFICATIONS = "pushNotifications"


class Skill(BaseModel):
    """에이전트 스킬 (능력 단위)"""
    id: str = Field(..., description="스킬 고유 ID")
    name: str = Field(..., description="스킬 이름")
    description: str = Field(..., description="스킬 설명")
    tags: List[str] = Field(default_factory=list, description="스킬 태그")
    input_modes: List[str] = Field(
        default=["application/json", "text/plain"],
        description="지원 입력 형식"
    )
    output_modes: List[str] = Field(
        default=["application/json", "text/plain"],
        description="지원 출력 형식"
    )


class Capabilities(BaseModel):
    """에이전트 기능"""
    streaming: bool = Field(False, description="스트리밍 지원")
    push_notifications: bool = Field(False, description="푸시 알림 지원")
    extensions: Dict[str, Any] = Field(default_factory=dict, description="확장 기능")


class SecurityScheme(BaseModel):
    """보안 스킴"""
    type: str = Field(..., description="인증 타입 (apiKey, http, oauth2, openIdConnect)")
    scheme: Optional[str] = Field(None, description="HTTP 인증 스킴 (bearer, basic)")
    bearer_format: Optional[str] = Field(None, description="Bearer 토큰 형식")


class AgentCard(BaseModel):
    """A2A Agent Card (에이전트 메타데이터)"""

    # 필수 필드
    protocol_version: str = Field("0.2.5", description="A2A 프로토콜 버전")
    name: str = Field(..., description="에이전트 이름")
    description: str = Field(..., description="에이전트 설명")
    url: str = Field(..., description="에이전트 서비스 엔드포인트 (HTTPS)")
    version: str = Field("1.0.0", description="에이전트 버전")
    skills: List[Skill] = Field(..., description="에이전트 스킬 목록")

    # 입출력 모드
    default_input_modes: List[str] = Field(
        default=["application/json", "text/plain"],
        description="기본 입력 형식"
    )
    default_output_modes: List[str] = Field(
        default=["application/json", "text/plain"],
        description="기본 출력 형식"
    )

    # 선택 필드
    capabilities: Capabilities = Field(
        default_factory=Capabilities,
        description="에이전트 기능"
    )
    security_schemes: Optional[Dict[str, SecurityScheme]] = Field(
        None,
        description="보안 스킴"
    )
    icon_url: Optional[str] = Field(None, description="에이전트 아이콘 URL")

    # 메타데이터
    metadata: Dict[str, Any] = Field(default_factory=dict, description="추가 메타데이터")

    class Config:
        json_schema_extra = {
            "example": {
                "protocol_version": "0.2.5",
                "name": "DataAnalyst",
                "description": "데이터 분석 전문 에이전트",
                "url": "http://localhost:8001",
                "version": "1.0.0",
                "skills": [
                    {
                        "id": "data-analysis",
                        "name": "Data Analysis",
                        "description": "데이터 분석 및 인사이트 도출",
                        "tags": ["analytics", "statistics", "insights"]
                    }
                ]
            }
        }


class AgentRequest(BaseModel):
    """A2A 에이전트 요청"""
    query: str = Field(..., description="사용자 질문")
    context: Optional[Dict[str, Any]] = Field(None, description="컨텍스트 정보")
    conversation_id: Optional[str] = Field(None, description="대화 ID")
    required_skills: Optional[List[str]] = Field(None, description="필요한 스킬 ID")
    auth_token: Optional[str] = Field(None, description="OAuth bearer token for tool execution")


class AgentResponse(BaseModel):
    """A2A 에이전트 응답"""
    agent_name: str = Field(..., description="응답 에이전트")
    response: str = Field(..., description="응답 내용")
    conversation_id: Optional[str] = Field(None, description="대화 ID")
    delegated_to: Optional[List[str]] = Field(None, description="위임된 에이전트들")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="메타데이터")
