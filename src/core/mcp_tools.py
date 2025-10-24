"""
MCP Tools Integration
Agent Framework용 MCP Tool 래퍼 (MCP 클라이언트 사용)
"""
import json
import asyncio
from typing import Any, Callable, Optional, Dict, List
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPTool:
    """MCP Tool 베이스 클래스"""

    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable
    ):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function

    async def execute(self, **kwargs) -> Any:
        """Tool 실행"""
        return await self.function(**kwargs) if hasattr(self.function, '__call__') else self.function(**kwargs)

    def to_agent_tool(self) -> Dict[str, Any]:
        """Agent Framework Tool 형식으로 변환"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            }
        }


class TavilySearchTool(MCPTool):
    """Tavily Search MCP Tool"""

    def __init__(self, api_key: str):
        self.client = TavilyClient(api_key=api_key)

        super().__init__(
            name="tavily_search",
            description="웹 검색을 통해 최신 정보를 조회합니다. 기술 문서, 뉴스, 트렌드 등을 찾을 때 사용하세요.",
            parameters={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "검색할 질문 또는 키워드"
                    },
                    "search_depth": {
                        "type": "string",
                        "enum": ["basic", "advanced"],
                        "description": "검색 깊이 (basic: 빠른 검색, advanced: 심층 검색)",
                        "default": "basic"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "반환할 최대 결과 수",
                        "default": 5
                    }
                },
                "required": ["query"]
            },
            function=self._search
        )

    def _search(self, query: str, search_depth: str = "basic", max_results: int = 5) -> str:
        """Tavily 검색 실행"""
        try:
            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results
            )

            # 결과 포맷팅
            results = []
            for idx, result in enumerate(response.get("results", []), 1):
                results.append(
                    f"{idx}. **{result.get('title', 'No title')}**\n"
                    f"   URL: {result.get('url', 'N/A')}\n"
                    f"   내용: {result.get('content', 'No content')}\n"
                )

            if not results:
                return "검색 결과가 없습니다."

            return "\n".join(results)

        except Exception as e:
            return f"검색 중 오류 발생: {str(e)}"


class TavilyQnATool(MCPTool):
    """Tavily Q&A MCP Tool - 질문에 대한 직접 답변"""

    def __init__(self, api_key: str):
        self.client = TavilyClient(api_key=api_key)

        super().__init__(
            name="tavily_qna",
            description="질문에 대한 간결한 답변을 제공합니다. 빠른 사실 확인이나 간단한 질문에 적합합니다.",
            parameters={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "답변을 원하는 질문"
                    }
                },
                "required": ["query"]
            },
            function=self._qna_search
        )

    def _qna_search(self, query: str) -> str:
        """Tavily Q&A 검색"""
        try:
            answer = self.client.qna_search(query=query)
            return answer if answer else "답변을 찾을 수 없습니다."
        except Exception as e:
            return f"Q&A 검색 중 오류 발생: {str(e)}"


class MCPToolRegistry:
    """MCP Tool 레지스트리"""

    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}

    def register(self, tool: MCPTool):
        """Tool 등록"""
        self.tools[tool.name] = tool
        print(f"✅ MCP Tool registered: {tool.name}")

    def get_tool(self, name: str) -> Optional[MCPTool]:
        """Tool 조회"""
        return self.tools.get(name)

    def list_tools(self) -> List[str]:
        """등록된 Tool 목록"""
        return list(self.tools.keys())

    def get_agent_tools(self) -> List[Dict[str, Any]]:
        """Agent Framework용 Tool 목록"""
        return [tool.to_agent_tool() for tool in self.tools.values()]

    async def execute_tool(self, name: str, **kwargs) -> Any:
        """Tool 실행"""
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool not found: {name}")

        return await tool.execute(**kwargs)
