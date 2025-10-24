"""A2A Client"""
import httpx
from typing import Optional, List, Dict
from ..models.agent_card import AgentCard, AgentRequest, AgentResponse


class A2AClient:
    """A2A protocol client"""

    def __init__(self, registry_url: str = "http://registry:8080"):
        self.registry_url = registry_url
        self.client = httpx.AsyncClient(timeout=30.0)
        self._agent_cache: Dict[str, AgentCard] = {}

    async def discover_agent(self, agent_name: str) -> Optional[AgentCard]:
        """Discover agent from registry"""
        if agent_name in self._agent_cache:
            return self._agent_cache[agent_name]

        try:
            response = await self.client.get(
                f"{self.registry_url}/agents/{agent_name}/card"
            )
            response.raise_for_status()

            card_data = response.json()
            agent_card = AgentCard(**card_data)

            self._agent_cache[agent_name] = agent_card
            return agent_card
        except Exception as e:
            print(f"[A2A] Agent discovery failed for {agent_name}: {e}")
            return None

    async def discover_by_skill(self, skill_id: str) -> List[AgentCard]:
        """Discover agents by skill"""
        try:
            response = await self.client.get(
                f"{self.registry_url}/agents/skill/{skill_id}"
            )
            response.raise_for_status()

            agents_data = response.json()
            return [AgentCard(**agent) for agent in agents_data]
        except Exception as e:
            print(f"[A2A] Skill-based discovery failed for {skill_id}: {e}")
            return []

    async def call_agent(
        self,
        agent_name: str,
        request: AgentRequest
    ) -> Optional[AgentResponse]:
        """Call agent via A2A protocol"""
        agent_card = await self.discover_agent(agent_name)
        if not agent_card:
            return None

        try:
            response = await self.client.post(
                f"{agent_card.url}/a2a/query",
                json=request.model_dump()
            )
            response.raise_for_status()

            response_data = response.json()
            return AgentResponse(**response_data)
        except Exception as e:
            print(f"[A2A] Call failed to {agent_name}: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    async def close(self):
        """Close client"""
        await self.client.aclose()
