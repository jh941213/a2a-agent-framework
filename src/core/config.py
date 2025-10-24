"""Core Configuration"""
import os
from typing import Optional
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class AzureOpenAIConfig(BaseModel):
    """Azure OpenAI configuration"""
    endpoint: str
    api_key: str
    deployment: str
    api_version: str = "2024-12-01-preview"


class RedisConfig(BaseModel):
    """Redis configuration"""
    url: str = "redis://localhost:6379"
    db: int = 0


class MCPConfig(BaseModel):
    """MCP server configuration"""
    context7_url: Optional[str] = None
    enabled: bool = True


class Settings(BaseSettings):
    """Global settings"""

    # Azure OpenAI
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_deployment: str
    azure_openai_api_version: str = "2024-12-01-preview"

    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_db: int = 0

    # MCP
    mcp_enabled: bool = True
    mcp_context7_url: Optional[str] = None

    # Tavily Search
    tavily_api_key: Optional[str] = None

    # Registry
    registry_url: str = "http://localhost:8000"

    # Service
    service_name: str = "ktds-agent"
    service_port: int = 8000

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def azure_openai_config(self) -> AzureOpenAIConfig:
        return AzureOpenAIConfig(
            endpoint=self.azure_openai_endpoint,
            api_key=self.azure_openai_api_key,
            deployment=self.azure_openai_deployment,
            api_version=self.azure_openai_api_version
        )

    @property
    def redis_config(self) -> RedisConfig:
        return RedisConfig(url=self.redis_url, db=self.redis_db)

    @property
    def mcp_config(self) -> MCPConfig:
        return MCPConfig(
            enabled=self.mcp_enabled,
            context7_url=self.mcp_context7_url
        )


settings = Settings()
