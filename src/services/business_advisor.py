"""Business Advisor Agent Service"""
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import uvicorn
import httpx

from ..core.agent_base import BaseAgent, logging_agent_middleware, logging_function_middleware
from ..core.conversation import ConversationStore
from ..core.config import settings
from ..core.tools import BUSINESS_ADVISOR_TOOLS
from ..models.agent_card import Skill, AgentRequest, AgentResponse, AgentCard
from ..models.responses import HealthResponse


conversation_store = ConversationStore(
    redis_url=settings.redis_url,
    db=settings.redis_db
)

SKILLS = [
    Skill(
        id="business-strategy",
        name="Business Strategy",
        description="Business strategy and direction",
        tags=["strategy", "planning", "growth"]
    ),
    Skill(
        id="market-analysis",
        name="Market Analysis",
        description="Market and competitive analysis",
        tags=["market", "competition", "research"]
    )
]

agent = BaseAgent(
    name="BusinessAdvisor",
    instructions="""You are a business strategy consultant.

Capabilities:
- Business strategy and direction
- Market and competitive analysis
- Growth strategy and innovation
- Business model optimization

Collaboration with other experts:
- Data-driven analysis needs → DataAnalyst
- Technical feasibility needs → TechnicalExpert

Always provide practical and actionable advice.""",
    skills=SKILLS,
    conversation_store=conversation_store,
    enable_a2a=True,
    tools=BUSINESS_ADVISOR_TOOLS,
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
    title="Business Advisor Agent",
    lifespan=lifespan
)


async def register_to_registry():
    """Register agent card to registry"""
    agent_card = agent.as_agent_card(url="http://business-advisor:8002")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.registry_url}/agents/BusinessAdvisor/card",
                json=agent_card.model_dump()
            )
            response.raise_for_status()
            print("[BusinessAdvisor] Registered to Registry")
    except Exception as e:
        print(f"[BusinessAdvisor] Failed to register: {e}")


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="business-advisor")


@app.get("/.well-known/agent.json")
async def well_known() -> AgentCard:
    """A2A Agent Card"""
    return agent.as_agent_card(url="http://business-advisor:8002")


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
    uvicorn.run(app, host="0.0.0.0", port=8002)
