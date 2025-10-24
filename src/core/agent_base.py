"""Agent Framework Base Agent"""
from typing import Optional, Callable, Awaitable, Any, List
from agent_framework.azure import AzureOpenAIChatClient
from agent_framework import AgentRunContext, FunctionInvocationContext
from .config import settings
from .conversation import ConversationStore
from .a2a_client import A2AClient
from ..models.agent_card import AgentCard, Skill, AgentRequest, AgentResponse


async def logging_agent_middleware(
    context: AgentRunContext,
    next: Callable[[AgentRunContext], Awaitable[None]]
) -> None:
    """Log agent execution."""
    agent_name = context.agent.name if hasattr(context, 'agent') else "Unknown"
    print(f"[{agent_name}] Agent started")
    await next(context)
    print(f"[{agent_name}] Agent finished")


async def logging_function_middleware(
    context: FunctionInvocationContext,
    next: Callable[[FunctionInvocationContext], Awaitable[None]]
) -> None:
    """Log function invocations."""
    function_name = context.function.name
    print(f"[Function] {function_name}")
    await next(context)
    print(f"[Function] {function_name} -> {str(context.result)[:100]}")


class BaseAgent:
    """Base agent with A2A and Function Tools support."""

    def __init__(
        self,
        name: str,
        instructions: str,
        skills: List[Skill],
        conversation_store: Optional[ConversationStore] = None,
        enable_a2a: bool = True,
        tools: Optional[List[Callable]] = None,
        middleware: Optional[List[Callable]] = None
    ):
        self.name = name
        self.instructions = instructions
        self.skills = skills
        self.conversation_store = conversation_store
        self.enable_a2a = enable_a2a
        self.tools = tools or []
        self.middleware = middleware or []
        self._current_auth_token: Optional[str] = None  # Store current request's auth token

        self.a2a_client: Optional[A2AClient] = None
        if enable_a2a:
            self.a2a_client = A2AClient()

        self.chat_client = AzureOpenAIChatClient(
            endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            deployment_name=settings.azure_openai_deployment,
            api_version=settings.azure_openai_api_version,
        )

        # Wrap tools with auth token injection
        wrapped_tools = [self._create_tool_wrapper(tool) for tool in self.tools] if self.tools else []

        enhanced_instructions = self._build_instructions_with_features()
        self.agent = self.chat_client.create_agent(
            name=name,
            instructions=enhanced_instructions,
            tools=wrapped_tools if wrapped_tools else None,
            middleware=self.middleware if self.middleware else None
        )

        self._thread = None

    def _create_tool_wrapper(self, original_tool):
        """Create a wrapper that injects auth_token"""
        async def wrapped_tool(*args, **kwargs):
            # Inject current auth token if tool accepts it
            import inspect
            sig = inspect.signature(original_tool)
            if 'auth_token' in sig.parameters:
                kwargs['auth_token'] = self._current_auth_token
            return await original_tool(*args, **kwargs)

        # Preserve original function metadata
        wrapped_tool.__name__ = original_tool.__name__
        wrapped_tool.__doc__ = original_tool.__doc__
        wrapped_tool.__annotations__ = original_tool.__annotations__
        return wrapped_tool

    def _build_instructions_with_features(self) -> str:
        """A2A + Tools 기능을 포함한 instructions 생성"""
        base = self.instructions
        additional_instructions = []

        # A2A 협업 지시 (수동 위임 방식 - 하위 호환성)
        if self.enable_a2a:
            a2a_instructions = """

**A2A 협업 기능**
당신은 다른 전문가 에이전트들과 협업할 수 있습니다.

질문이 당신의 전문 분야를 벗어나거나, 다른 전문가의 도움이 필요하면:
1. 필요한 전문가를 명시하세요 (예: "DataAnalyst에게 위임", "TechnicalExpert 협업 필요")
2. 어떤 도움이 필요한지 구체적으로 설명하세요

응답 형식:
- 직접 답변 가능: 일반 응답
- 협업 필요: "DELEGATE: [에이전트명] - [요청 내용]"
"""
            additional_instructions.append(a2a_instructions)

        # agent-framework Tools 안내
        if self.tools:
            tools_instructions = f"""

**사용 가능한 도구 (Function Tools)**
당신은 다음 도구들을 사용할 수 있습니다:
{', '.join([getattr(t, '__name__', str(t)) for t in self.tools])}

필요한 경우 적극적으로 도구를 활용하여 정확한 정보를 제공하세요.
"""
            additional_instructions.append(tools_instructions)

        return base + ''.join(additional_instructions)

    async def run(
        self,
        query: str,
        conversation_id: Optional[str] = None,
        run_middleware: Optional[List[Callable]] = None,  # Run-level 미들웨어
        auth_token: Optional[str] = None  # OAuth token for tool gateway
    ) -> AgentResponse:
        """에이전트 실행 (멀티턴 대화 + A2A 협업 지원)"""

        # Set auth token for tool wrapper to use
        self._current_auth_token = auth_token

        # 멀티턴 대화 지원: 과거 대화 불러오기
        enhanced_query = query
        if conversation_id and self.conversation_store:
            messages = await self.conversation_store.get_messages(
                conversation_id,
                limit=10  # 최근 10개 메시지
            )

            if messages:
                # 과거 대화를 컨텍스트로 포함
                context_lines = []
                for msg in messages:
                    role = "User" if msg.role == "user" else "Assistant"
                    context_lines.append(f"{role}: {msg.content}")

                conversation_context = "\n".join(context_lines)
                enhanced_query = f"""Previous conversation:
{conversation_context}

Current question:
{query}"""
                print(f"[{self.name}] Loaded {len(messages)} messages")

        # agent-framework run (미들웨어는 자동 적용됨)
        # Run-level 미들웨어가 있으면 추가로 적용
        if run_middleware:
            result = await self.agent.run(enhanced_query, middleware=run_middleware)
        else:
            result = await self.agent.run(enhanced_query)

        response_text = str(result)

        # A2A 협업 처리
        delegated_agents = []
        if self.enable_a2a and self.a2a_client:
            response_text, delegated_agents = await self._handle_delegation(
                response_text,
                query,
                conversation_id
            )

        # 대화 이력 저장
        if conversation_id and self.conversation_store:
            await self.conversation_store.add_message(
                conversation_id=conversation_id,
                role="user",
                content=query,
                agent_id=self.name
            )
            await self.conversation_store.add_message(
                conversation_id=conversation_id,
                role="assistant",
                content=response_text,
                metadata={
                    "agent": self.name,
                    "delegated_to": delegated_agents
                },
                agent_id=self.name
            )

        return AgentResponse(
            agent_name=self.name,
            response=response_text,
            conversation_id=conversation_id,
            delegated_to=delegated_agents if delegated_agents else None
        )

    async def _handle_delegation(
        self,
        response: str,
        original_query: str,
        conversation_id: Optional[str]
    ) -> tuple[str, List[str]]:
        """A2A 위임 처리"""

        # DELEGATE 키워드 검사
        if "DELEGATE:" not in response:
            return response, []

        delegated_agents = []
        final_response = response

        # 간단한 파싱 (실제로는 더 정교한 파싱 필요)
        lines = response.split("\n")
        for line in lines:
            if line.startswith("DELEGATE:"):
                # "DELEGATE: DataAnalyst - 매출 데이터 분석 필요"
                parts = line.replace("DELEGATE:", "").strip().split("-", 1)
                if len(parts) == 2:
                    agent_name = parts[0].strip()
                    delegation_query = parts[1].strip()

                    print(f"[{self.name}] Delegating to {agent_name}")

                    # A2A 호출
                    if self.a2a_client:
                        delegation_request = AgentRequest(
                            query=delegation_query,
                            conversation_id=conversation_id,
                            context={"delegated_by": self.name}
                        )

                        delegation_response = await self.a2a_client.call_agent(
                            agent_name,
                            delegation_request
                        )

                        if delegation_response:
                            delegated_agents.append(agent_name)
                            # 위임 응답을 원본 응답에 추가
                            final_response += f"\n\n[{agent_name}의 분석]\n{delegation_response.response}"

        return final_response, delegated_agents

    def as_agent_card(self, url: str) -> AgentCard:
        """A2A Agent Card 생성"""
        return AgentCard(
            name=self.name,
            description=self.instructions,
            url=url,
            skills=self.skills,
            version="1.0.0"
        )

    def as_mcp_tool(self) -> dict:
        """Agent를 MCP Tool로 노출"""
        return {
            "name": self.name,
            "description": self.instructions,
            "agent": self.agent,
        }

    async def close(self):
        """리소스 정리"""
        if self.a2a_client:
            await self.a2a_client.close()
