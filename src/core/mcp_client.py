"""
MCP Client
MCP 서버 연결 및 Tool 관리 (Stdio 방식)
"""
import asyncio
from typing import Any, Dict, List, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from .config import settings


class MCPClient:
    """MCP 서버 클라이언트 (Tavily MCP)"""

    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.tools: List[Dict] = []
        self._context_manager = None
        self._read_stream = None
        self._write_stream = None

    async def connect_tavily(self):
        """Tavily MCP 서버 연결"""
        if not settings.tavily_api_key:
            print("⚠️ TAVILY_API_KEY not configured, skipping Tavily MCP")
            return False

        try:
            server_params = StdioServerParameters(
                command="npx",
                args=["-y", "tavily-mcp@latest"],
                env={"TAVILY_API_KEY": settings.tavily_api_key}
            )

            # Context manager를 저장하여 나중에 정리 가능하도록
            self._context_manager = stdio_client(server_params)
            self._read_stream, self._write_stream = await self._context_manager.__aenter__()

            # Session 생성
            self.session = ClientSession(self._read_stream, self._write_stream)
            await self.session.__aenter__()

            # 초기화
            await self.session.initialize()

            # 사용 가능한 Tool 목록 조회
            tools_response = await self.session.list_tools()
            self.tools = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
                for tool in tools_response.tools
            ]

            print(f"✅ Connected to Tavily MCP: {len(self.tools)} tools available")
            for tool in self.tools:
                print(f"   - {tool['name']}: {tool['description']}")

            return True

        except Exception as e:
            print(f"⚠️ Failed to connect to Tavily MCP: {e}")
            import traceback
            traceback.print_exc()
            return False

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """MCP Tool 호출"""
        if not self.session:
            raise ValueError("MCP client not connected. Call connect_tavily() first.")

        try:
            result = await self.session.call_tool(tool_name, arguments=arguments)
            return result
        except Exception as e:
            print(f"⚠️ MCP tool call failed ({tool_name}): {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_tools(self) -> List[Dict]:
        """사용 가능한 Tool 목록 조회"""
        return self.tools

    async def close(self):
        """MCP 연결 종료"""
        try:
            if self.session:
                await self.session.__aexit__(None, None, None)
                self.session = None

            if self._context_manager:
                await self._context_manager.__aexit__(None, None, None)
                self._context_manager = None

            print("✅ Closed Tavily MCP connection")
        except Exception as e:
            print(f"⚠️ Error closing MCP connection: {e}")


# 글로벌 MCP 클라이언트 인스턴스
mcp_client = MCPClient()
