"""Agent Framework Function Tools"""
import os
import httpx
from typing import Annotated, Dict, Any
from pydantic import Field


async def call_tool_gateway(
    tool_name: Annotated[str, Field(description="Name of the tool to execute (e.g., get_current_time, web_search, database_query)")],
    parameters: Annotated[Dict[str, Any], Field(description="Tool parameters as JSON object")] = None,
    auth_token: Annotated[str, Field(description="OAuth bearer token for authentication")] = None
) -> Annotated[str, "Tool execution result"]:
    """
    Execute a tool through the Tool Gateway with RBAC permission check.

    Available tools:
    - get_current_time: Get current time (parameters: {"timezone": "UTC"})
    - web_search: Search the web (parameters: {"query": "search term"})
    - database_query: Query database (parameters: {"query": "SQL"})
    - deploy_service: Deploy service (parameters: {"service": "name"})
    """
    if parameters is None:
        parameters = {}

    if not auth_token:
        return "Error: No authentication token provided. User must be authenticated."

    tool_gateway_url = os.getenv("TOOL_GATEWAY_URL", "http://localhost:8200")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{tool_gateway_url}/tools/execute",
                headers={
                    "Authorization": f"Bearer {auth_token}",
                    "Content-Type": "application/json"
                },
                json={
                    "tool_name": tool_name,
                    "parameters": parameters
                },
                timeout=30.0
            )

            if response.status_code == 403:
                return f"Permission denied: You do not have access to tool '{tool_name}'"
            elif response.status_code == 401:
                return "Authentication failed: Invalid or expired token"
            elif response.status_code != 200:
                return f"Tool execution failed: {response.text}"

            result = response.json()
            if result.get("success"):
                return str(result.get("result", {}).get("output", "No output"))
            else:
                return f"Tool error: {result.get('error', 'Unknown error')}"

    except httpx.TimeoutException:
        return f"Tool execution timeout for '{tool_name}'"
    except Exception as e:
        return f"Error calling tool gateway: {str(e)}"


TECHNICAL_EXPERT_TOOLS = [call_tool_gateway]
DATA_ANALYST_TOOLS = [call_tool_gateway]
BUSINESS_ADVISOR_TOOLS = [call_tool_gateway]
