"""Domain Entities"""
from pydantic import BaseModel, Field
from typing import Optional


class Agent(BaseModel):
    """에이전트 엔티티"""
    name: str
    description: str
    capabilities: list[str]
    url: str


class ConversationContext(BaseModel):
    """대화 컨텍스트"""
    conversation_id: str
    agent_name: str
    user_query: str
    history: list[dict] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
