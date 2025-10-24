"""Technical Expert Agent Service"""
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import uvicorn
import httpx

from ..core.agent_base import BaseAgent, logging_agent_middleware, logging_function_middleware
from ..core.conversation import ConversationStore
from ..core.config import settings
from ..core.tools import TECHNICAL_EXPERT_TOOLS
from ..models.agent_card import Skill, AgentRequest, AgentResponse, AgentCard
from ..models.responses import HealthResponse


conversation_store = ConversationStore(
    redis_url=settings.redis_url,
    db=settings.redis_db
)

SKILLS = [
    Skill(
        id="technical-architecture",
        name="Technical Architecture",
        description="Technical architecture design and review",
        tags=["architecture", "design", "system-design"]
    ),
    Skill(
        id="performance-optimization",
        name="Performance Optimization",
        description="Performance optimization and scaling",
        tags=["performance", "optimization", "scaling"]
    ),
    Skill(
        id="security-audit",
        name="Security Audit",
        description="Security audit and compliance",
        tags=["security", "audit", "compliance"]
    )
]

agent = BaseAgent(
    name="TechnicalExpert",
    instructions="""You are a technical consulting expert.

Capabilities:
- Technical architecture design and review
- Performance optimization and scaling
- Security and compliance
- Tech stack selection and evaluation
- Framework and library recommendations

Available tools:
- get_current_time: Query current time (timezone specification available)

Use current time when needed to provide accurate information to users.""",
    skills=SKILLS,
    conversation_store=conversation_store,
    enable_a2a=False,
    tools=TECHNICAL_EXPERT_TOOLS,
    middleware=[logging_agent_middleware, logging_function_middleware]
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    await conversation_store.connect()
    await register_to_registry()
    yield
    await conversation_store.disconnect()
    await agent.close()


app = FastAPI(
    title="Technical Expert Agent",
    lifespan=lifespan
)


async def register_to_registry():
    """Register agent card to registry"""
    agent_card = agent.as_agent_card(url="http://technical-expert:8003")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.registry_url}/agents/TechnicalExpert/card",
                json=agent_card.model_dump()
            )
            response.raise_for_status()
            print("[TechnicalExpert] Registered to Registry")
    except Exception as e:
        print(f"[TechnicalExpert] Failed to register: {e}")


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="technical-expert")


@app.get("/.well-known/agent.json")
async def well_known() -> AgentCard:
    """A2A Agent Card"""
    return agent.as_agent_card(url="http://technical-expert:8003")


@app.post("/a2a/query")
async def a2a_query(request: AgentRequest) -> AgentResponse:
    """A2A query endpoint"""
    try:
        response = await agent.run(
            query=request.query,
            conversation_id=request.conversation_id,
            auth_token=request.auth_token
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
