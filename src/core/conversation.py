"""Conversation Management"""
from typing import List, Dict, Optional
from datetime import datetime
from pydantic import BaseModel
import redis.asyncio as redis
import json


class ConversationMessage(BaseModel):
    """Conversation message"""
    role: str
    content: str
    timestamp: datetime = datetime.now()
    metadata: Dict = {}


class Conversation(BaseModel):
    """Conversation session"""
    id: str
    agent_id: str
    messages: List[ConversationMessage] = []
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    metadata: Dict = {}


class ConversationStore:
    """Redis-based conversation store"""

    def __init__(self, redis_url: str = "redis://localhost:6379", db: int = 0):
        self.redis_url = redis_url
        self.db = db
        self._client: Optional[redis.Redis] = None

    async def connect(self):
        """Connect to Redis"""
        if not self._client:
            self._client = await redis.from_url(
                self.redis_url,
                db=self.db,
                encoding="utf-8",
                decode_responses=True
            )

    async def disconnect(self):
        """Disconnect from Redis"""
        if self._client:
            await self._client.close()

    def _key(self, conversation_id: str) -> str:
        """Generate Redis key"""
        return f"conversation:{conversation_id}"

    async def create(self, conversation: Conversation) -> Conversation:
        """Create conversation"""
        await self.connect()
        key = self._key(conversation.id)

        await self._client.set(
            key,
            conversation.model_dump_json(),
            ex=86400 * 7
        )

        return conversation

    async def get(self, conversation_id: str) -> Optional[Conversation]:
        """Get conversation"""
        await self.connect()
        key = self._key(conversation_id)

        data = await self._client.get(key)
        if not data:
            return None

        return Conversation.model_validate_json(data)

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Dict = {},
        agent_id: str = "unknown"
    ) -> Optional[Conversation]:
        """Add message to conversation"""
        conversation = await self.get(conversation_id)
        if not conversation:
            conversation = Conversation(
                id=conversation_id,
                agent_id=agent_id
            )

        message = ConversationMessage(
            role=role,
            content=content,
            metadata=metadata
        )

        conversation.messages.append(message)
        conversation.updated_at = datetime.now()

        await self.create(conversation)
        return conversation

    async def get_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None
    ) -> List[ConversationMessage]:
        """Get messages from conversation"""
        conversation = await self.get(conversation_id)
        if not conversation:
            return []

        messages = conversation.messages
        if limit:
            messages = messages[-limit:]

        return messages

    async def clear(self, conversation_id: str):
        """Delete conversation"""
        await self.connect()
        key = self._key(conversation_id)
        await self._client.delete(key)
