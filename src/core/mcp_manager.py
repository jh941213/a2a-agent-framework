"""MCP Manager for dynamic server configuration"""
import json
import os
from typing import Dict, List, Optional, Any
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPServerConfig:
    """MCP server configuration."""
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.command = config.get("command")
        self.args = config.get("args", [])
        self.env = config.get("env", {})
        self.description = config.get("description", "")
        self.enabled = config.get("enabled", True)

    def resolve_env_vars(self) -> Dict[str, str]:
        """Resolve environment variables."""
        resolved = {}
        for key, value in self.env.items():
            if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                env_var = value[2:-1]
                resolved[key] = os.getenv(env_var, "")
            else:
                resolved[key] = value
        return resolved


class MCPServerConnection:
    """Single MCP server connection."""
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self.session: Optional[ClientSession] = None
        self.tools: List[Dict] = []
        self._context_manager = None
        self._read_stream = None
        self._write_stream = None

    async def connect(self) -> bool:
        """Connect to MCP server."""
        if not self.config.enabled:
            print(f"[MCP] {self.config.name} disabled")
            return False

        try:
            server_params = StdioServerParameters(
                command=self.config.command,
                args=self.config.args,
                env=self.config.resolve_env_vars()
            )

            self._context_manager = stdio_client(server_params)
            self._read_stream, self._write_stream = await self._context_manager.__aenter__()

            self.session = ClientSession(self._read_stream, self._write_stream)
            await self.session.__aenter__()
            await self.session.initialize()

            tools_response = await self.session.list_tools()
            self.tools = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
                for tool in tools_response.tools
            ]

            print(f"[MCP] Connected to {self.config.name}: {len(self.tools)} tools")
            return True

        except Exception as e:
            print(f"[MCP] Failed to connect {self.config.name}: {e}")
            return False

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call MCP tool."""
        if not self.session:
            raise ValueError(f"{self.config.name} not connected")

        try:
            result = await self.session.call_tool(tool_name, arguments=arguments)
            return result
        except Exception as e:
            print(f"[MCP] Tool call failed ({self.config.name}.{tool_name}): {e}")
            return None

    async def close(self):
        """Close connection."""
        try:
            if self.session:
                await self.session.__aexit__(None, None, None)
                self.session = None

            if self._context_manager:
                await self._context_manager.__aexit__(None, None, None)
                self._context_manager = None

            print(f"[MCP] Closed {self.config.name}")
        except Exception as e:
            print(f"[MCP] Error closing {self.config.name}: {e}")


class MCPManager:
    """MCP server integration manager"""

    def __init__(self, config_path: str = "mcp.json"):
        self.config_path = Path(config_path)
        self.servers: Dict[str, MCPServerConnection] = {}

    def load_config(self) -> Dict[str, MCPServerConfig]:
        """Load mcp.json configuration file"""
        if not self.config_path.exists():
            print(f"[MCP] Config not found: {self.config_path}")
            return {}

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)

            servers = {}
            for name, server_config in config_data.get("mcpServers", {}).items():
                servers[name] = MCPServerConfig(name, server_config)

            print(f"[MCP] Loaded {len(servers)} server configs from {self.config_path}")
            return servers

        except Exception as e:
            print(f"[MCP] Failed to load config: {e}")
            return {}

    async def connect_all(self):
        """Connect to all enabled MCP servers"""
        configs = self.load_config()

        for name, config in configs.items():
            if config.enabled:
                connection = MCPServerConnection(config)
                success = await connection.connect()
                if success:
                    self.servers[name] = connection

        print(f"[MCP] Connected {len(self.servers)} servers")

    async def connect_server(self, server_name: str) -> bool:
        """Connect to specific MCP server"""
        configs = self.load_config()

        if server_name not in configs:
            print(f"[MCP] Server '{server_name}' not found in config")
            return False

        config = configs[server_name]
        connection = MCPServerConnection(config)
        success = await connection.connect()

        if success:
            self.servers[server_name] = connection

        return success

    def get_server(self, server_name: str) -> Optional[MCPServerConnection]:
        """Get specific server connection"""
        return self.servers.get(server_name)

    def get_all_tools(self) -> List[Dict]:
        """Get all tools from all MCP servers"""
        all_tools = []
        for server in self.servers.values():
            all_tools.extend(server.tools)
        return all_tools

    async def close_all(self):
        """Close all MCP server connections"""
        for server in self.servers.values():
            await server.close()
        self.servers.clear()


mcp_manager = MCPManager()
