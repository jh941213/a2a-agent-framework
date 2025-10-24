"""
Middleware System
에이전트 미들웨어 시스템
"""
from typing import Callable, Any, Awaitable, List
from abc import ABC, abstractmethod
from pydantic import BaseModel


class AgentContext(BaseModel):
    """에이전트 실행 컨텍스트"""
    agent_id: str
    query: str
    conversation_id: str | None = None
    metadata: dict = {}


class AgentResponse(BaseModel):
    """에이전트 응답"""
    content: str
    metadata: dict = {}


class Middleware(ABC):
    """미들웨어 베이스 클래스"""

    @abstractmethod
    async def process(
        self,
        context: AgentContext,
        next_handler: Callable[[AgentContext], Awaitable[AgentResponse]]
    ) -> AgentResponse:
        """미들웨어 처리"""
        pass


class LoggingMiddleware(Middleware):
    """로깅 미들웨어"""

    async def process(
        self,
        context: AgentContext,
        next_handler: Callable[[AgentContext], Awaitable[AgentResponse]]
    ) -> AgentResponse:
        print(f"🔵 [Request] Agent: {context.agent_id}, Query: {context.query[:50]}...")

        response = await next_handler(context)

        print(f"🟢 [Response] Agent: {context.agent_id}, Length: {len(response.content)}")

        return response


class RateLimitMiddleware(Middleware):
    """Rate Limit 미들웨어"""

    def __init__(self, max_requests: int = 10):
        self.max_requests = max_requests
        self.request_count = {}

    async def process(
        self,
        context: AgentContext,
        next_handler: Callable[[AgentContext], Awaitable[AgentResponse]]
    ) -> AgentResponse:
        # 간단한 카운팅 (실제로는 Redis 등 사용)
        count = self.request_count.get(context.agent_id, 0)

        if count >= self.max_requests:
            return AgentResponse(
                content="⚠️ Rate limit exceeded. Please try again later.",
                metadata={"error": "rate_limit"}
            )

        self.request_count[context.agent_id] = count + 1

        return await next_handler(context)


class ValidationMiddleware(Middleware):
    """입력 검증 미들웨어"""

    async def process(
        self,
        context: AgentContext,
        next_handler: Callable[[AgentContext], Awaitable[AgentResponse]]
    ) -> AgentResponse:
        # 쿼리 길이 검증
        if len(context.query) > 5000:
            return AgentResponse(
                content="⚠️ Query too long. Maximum 5000 characters.",
                metadata={"error": "validation_failed"}
            )

        # 빈 쿼리 검증
        if not context.query.strip():
            return AgentResponse(
                content="⚠️ Empty query not allowed.",
                metadata={"error": "validation_failed"}
            )

        return await next_handler(context)


class MiddlewareChain:
    """미들웨어 체인"""

    def __init__(self, middlewares: List[Middleware] = None):
        self.middlewares = middlewares or []

    def add(self, middleware: Middleware):
        """미들웨어 추가"""
        self.middlewares.append(middleware)

    async def execute(
        self,
        context: AgentContext,
        handler: Callable[[AgentContext], Awaitable[AgentResponse]]
    ) -> AgentResponse:
        """체인 실행"""

        async def build_chain(index: int) -> Callable:
            if index >= len(self.middlewares):
                return handler

            middleware = self.middlewares[index]
            next_handler = await build_chain(index + 1)

            async def wrapped(ctx: AgentContext) -> AgentResponse:
                return await middleware.process(ctx, next_handler)

            return wrapped

        chain = await build_chain(0)
        return await chain(context)
