"""Data Analyst Agent Service"""
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import uvicorn
import httpx

from ..core.agent_base import BaseAgent, logging_agent_middleware, logging_function_middleware
from ..core.conversation import ConversationStore
from ..core.config import settings
from ..core.tools import DATA_ANALYST_TOOLS
from ..models.agent_card import Skill, AgentRequest, AgentResponse, AgentCard
from ..models.responses import HealthResponse


conversation_store = ConversationStore(
    redis_url=settings.redis_url,
    db=settings.redis_db
)

SKILLS = [
    Skill(
        id="data-analysis",
        name="Data Analysis",
        description="Data analysis and insights",
        tags=["analytics", "statistics", "insights", "metrics"]
    ),
    Skill(
        id="data-visualization",
        name="Data Visualization",
        description="Data visualization recommendations",
        tags=["visualization", "charts", "dashboards"]
    )
]

agent = BaseAgent(
    name="DataAnalyst",
    instructions="""You are a data analysis expert.

Capabilities:
- Data analysis and insights
- Statistical analysis and visualization recommendations
- Business metrics interpretation
- Data quality assessment

Collaboration with other experts:
- Business strategy needs → BusinessAdvisor
- Technical implementation needs → TechnicalExpert

Always provide clear and specific analysis.""",
    skills=SKILLS,
    conversation_store=conversation_store,
    enable_a2a=True,
    tools=DATA_ANALYST_TOOLS,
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
    title="Data Analyst Agent",
    lifespan=lifespan
)


async def register_to_registry():
    """Register agent card to registry"""
    agent_card = agent.as_agent_card(url="http://data-analyst:8001")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.registry_url}/agents/DataAnalyst/card",
                json=agent_card.model_dump()
            )
            response.raise_for_status()
            print("[DataAnalyst] Registered to Registry")
    except Exception as e:
        print(f"[DataAnalyst] Failed to register: {e}")


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="data-analyst")


@app.get("/.well-known/agent.json")
async def well_known() -> AgentCard:
    """A2A Agent Card"""
    return agent.as_agent_card(url="http://data-analyst:8001")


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
    uvicorn.run(app, host="0.0.0.0", port=8001)
