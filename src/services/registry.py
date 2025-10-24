"""Registry Service"""
from fastapi import FastAPI, HTTPException
from typing import Dict, List
import uvicorn

from ..models.agent_card import AgentCard
from ..models.responses import HealthResponse


app = FastAPI(
    title="A2A Agent Registry",
    description="Agent Card Repository"
)


agent_cards: Dict[str, AgentCard] = {}


@app.get("/health")
async def health() -> HealthResponse:
    """Health check"""
    return HealthResponse(service="registry")


@app.post("/agents/{agent_name}/card")
async def register_agent(agent_name: str, card: AgentCard) -> dict:
    """Register agent card"""
    agent_cards[agent_name] = card
    print(f"[Registry] Agent registered: {agent_name}")
    return {"status": "registered", "agent": agent_name}


@app.get("/agents/{agent_name}/card")
async def get_agent_card(agent_name: str) -> AgentCard:
    """Get agent card"""
    if agent_name not in agent_cards:
        raise HTTPException(status_code=404, detail=f"Agent {agent_name} not found")

    return agent_cards[agent_name]


@app.get("/agents")
async def list_all_agents() -> Dict[str, AgentCard]:
    """List all agent cards"""
    return agent_cards


@app.get("/agents/skill/{skill_id}")
async def find_by_skill(skill_id: str) -> List[AgentCard]:
    """Find agents by skill"""
    matching_agents = []

    for card in agent_cards.values():
        for skill in card.skills:
            if skill.id == skill_id or skill_id in skill.tags:
                matching_agents.append(card)
                break

    return matching_agents


@app.get("/.well-known/agent.json")
async def well_known_registry() -> dict:
    """Registry agent card"""
    return {
        "protocol_version": "0.2.5",
        "name": "AgentRegistry",
        "description": "Agent Card Repository and Discovery Service",
        "url": "http://registry:8080",
        "version": "1.0.0",
        "skills": [
            {
                "id": "agent-discovery",
                "name": "Agent Discovery",
                "description": "Agent discovery and search",
                "tags": ["registry", "discovery", "a2a"]
            }
        ]
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
