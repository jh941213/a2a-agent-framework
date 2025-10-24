"""Initial Router Service"""
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import uuid
import uvicorn

from ..core.agent_base import BaseAgent
from ..core.conversation import ConversationStore
from ..core.a2a_client import A2AClient
from ..core.config import settings
from ..models.agent_card import Skill, AgentRequest, AgentResponse
from ..models.requests import OrchestrationRequest
from ..models.responses import OrchestrationResponse


conversation_store = ConversationStore(
    redis_url=settings.redis_url,
    db=settings.redis_db
)

a2a_client = A2AClient()

router_agent = BaseAgent(
    name="Router",
    instructions="""You are a router that analyzes user questions and selects the first expert to consult.

Available experts:
1. DataAnalyst: Data analysis, statistics, visualization, metrics
2. BusinessAdvisor: Business strategy, market analysis, growth strategy
3. TechnicalExpert: Technical architecture, performance optimization, security, tech stack

Important:
- Select only ONE expert
- The selected agent will collaborate with other experts via A2A if needed
- Even for complex questions, choose only the most suitable expert

Response format: Agent name only (e.g., "DataAnalyst")""",
    skills=[
        Skill(
            id="agent-routing",
            name="Agent Routing",
            description="Initial agent selection",
            tags=["routing", "orchestration"]
        )
    ],
    conversation_store=conversation_store,
    enable_a2a=False
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    await conversation_store.connect()
    yield
    await conversation_store.disconnect()
    await router_agent.close()
    await a2a_client.close()


app = FastAPI(
    title="Initial Router",
    description="A2A Entry Point - Initial agent selection",
    lifespan=lifespan
)


@app.post("/orchestrate")
async def orchestrate(request: OrchestrationRequest) -> OrchestrationResponse:
    """Initial agent selection and A2A collaboration start"""
    conversation_id = request.conversation_id or str(uuid.uuid4())

    try:
        router_response = await router_agent.run(
            query=request.query,
            use_middleware=False
        )

        selected_agent = router_response.response.strip()

        valid_agents = ["DataAnalyst", "BusinessAdvisor", "TechnicalExpert"]
        if selected_agent not in valid_agents:
            selected_agent = "TechnicalExpert"

        print(f"[Router] Selected: {selected_agent}")

        agent_request = AgentRequest(
            query=request.query,
            conversation_id=conversation_id
        )

        agent_response = await a2a_client.call_agent(selected_agent, agent_request)

        if not agent_response:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to call {selected_agent}"
            )

        all_agents = [selected_agent]
        if agent_response.delegated_to:
            all_agents.extend(agent_response.delegated_to)

        return OrchestrationResponse(
            query=request.query,
            selected_agents=all_agents,
            responses=[agent_response],
            conversation_id=conversation_id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "initial-router"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
