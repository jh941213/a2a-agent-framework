"""SQLAlchemy Database Models"""
from datetime import datetime
from typing import List
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Table, DateTime, Text
from sqlalchemy.orm import relationship, Mapped, mapped_column
from ..core.database import Base


user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
)


role_tools = Table(
    "role_tools",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("tool_id", Integer, ForeignKey("tools.id"), primary_key=True),
)


class UserDB(Base):
    """User database model"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    roles: Mapped[List["RoleDB"]] = relationship(
        "RoleDB", secondary=user_roles, back_populates="users"
    )
    tokens: Mapped[List["OAuthTokenDB"]] = relationship(
        "OAuthTokenDB", back_populates="user", cascade="all, delete-orphan"
    )


class RoleDB(Base):
    """Role database model"""
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)

    users: Mapped[List["UserDB"]] = relationship(
        "UserDB", secondary=user_roles, back_populates="roles"
    )
    tools: Mapped[List["ToolDB"]] = relationship(
        "ToolDB", secondary=role_tools, back_populates="roles"
    )


class ToolDB(Base):
    """Tool database model"""
    __tablename__ = "tools"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    endpoint: Mapped[str] = mapped_column(String(255))

    roles: Mapped[List["RoleDB"]] = relationship(
        "RoleDB", secondary=role_tools, back_populates="tools"
    )


class OAuthTokenDB(Base):
    """OAuth token database model"""
    __tablename__ = "oauth_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    token: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["UserDB"] = relationship("UserDB", back_populates="tokens")


class ConversationDB(Base):
    """Conversation database model for persistent storage"""
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    conversation_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    agent_name: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped["UserDB"] = relationship("UserDB")
    messages: Mapped[List["ConversationMessageDB"]] = relationship(
        "ConversationMessageDB", back_populates="conversation", cascade="all, delete-orphan"
    )


class ConversationMessageDB(Base):
    """Conversation message database model"""
    __tablename__ = "conversation_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    conversation_id: Mapped[str] = mapped_column(String(255), ForeignKey("conversations.conversation_id"))
    role: Mapped[str] = mapped_column(String(50))
    content: Mapped[str] = mapped_column(Text)
    msg_metadata: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    conversation: Mapped["ConversationDB"] = relationship("ConversationDB", back_populates="messages")
