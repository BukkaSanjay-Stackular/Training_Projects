"""
Azure MCP (Model Context Protocol) Connector - Uses Azure MCP Server for data fetching.

This connector tries to connect to an Azure MCP server and use it for API calls.
If MCP is not available, it logs a warning but doesn't fail (the agent will use REST).

MCP Features:
- Automatic tool discovery
- Centralized authentication
- Schema validation
- Better error handling

Setup:
1. Start Azure MCP server: `npx @modelcontextprotocol/server-azure`
   OR from your manager's infrastructure
2. Set AZURE_MCP_SERVER_URL in .env
3. This connector will auto-detect and use it
"""

import os
import json
import asyncio
import subprocess
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)
load_dotenv()


class AzureMCPConnector:
    """
    MCP-based connector for Azure DevOps.
    
    Attempts to use Azure MCP server if available, otherwise signals to fallback to REST.
    """

    def __init__(
        self,
        server_url: Optional[str] = None,
        server_command: Optional[str] = None,
        org: Optional[str] = None,
        project: Optional[str] = None,
    ):
        """
        Initialize MCP connector.
        
        Args:
            server_url: URL to existing MCP server (e.g., http://localhost:3000)
            server_command: Command to start MCP server (e.g., "npx @modelcontextprotocol/server-azure")
            org: Azure organization
            project: Azure project
        """
        self.server_url = server_url or os.getenv("AZURE_MCP_SERVER_URL")
        self.server_command = server_command or os.getenv("AZURE_MCP_START_COMMAND")
        self.org = org or os.getenv("AZURE_DEVOPS_ORG")
        self.project = project or os.getenv("AZURE_DEVOPS_PROJECT")
        
        self.session = None
        self.is_connected = False
        self.available_tools: List[str] = []
        
        logger.info(f"[MCP] Initializing Azure MCP Connector")
        logger.info(f"[MCP] Server URL: {self.server_url}")
        logger.info(f"[MCP] Organization: {self.org}, Project: {self.project}")

    async def connect(self) -> bool:
        """
        Attempt to connect to MCP server.
        
        Returns:
            bool: True if connected successfully, False otherwise
        """
        try:
            # Try using mcp library if installed
            try:
                from mcp import ClientSession
                from mcp.client.stdio import StdioClientTransport
            except ImportError:
                logger.warning("[MCP] mcp library not installed. Install with: pip install mcp")
                self.is_connected = False
                return False
            
            if not self.server_url:
                logger.warning("[MCP] AZURE_MCP_SERVER_URL not configured. MCP disabled.")
                self.is_connected = False
                return False
            
            logger.info(f"[MCP] Attempting to connect to {self.server_url}")
            
            # Create transport (for now, we'll use HTTP-like approach)
            # In production, this would use proper MCP transport
            import httpx
            
            # Test connection with a simple health check
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.server_url}/health", timeout=5.0)
                if response.status_code != 200:
                    logger.warning(f"[MCP] Server health check failed: {response.status_code}")
                    self.is_connected = False
                    return False
            
            logger.info("[MCP] ✓ Successfully connected to Azure MCP server")
            self.is_connected = True
            
            # Try to list available tools
            await self._list_available_tools()
            return True
            
        except Exception as e:
            logger.warning(f"[MCP] Connection failed: {str(e)}")
            logger.warning("[MCP] Will fallback to REST API connector")
            self.is_connected = False
            return False

    async def _list_available_tools(self):
        """List available MCP tools."""
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.server_url}/tools", timeout=5.0)
                if response.status_code == 200:
                    tools = response.json()
                    self.available_tools = [t.get("name") for t in tools.get("tools", [])]
                    logger.info(f"[MCP] Available tools: {', '.join(self.available_tools)}")
        except Exception as e:
            logger.debug(f"[MCP] Could not list tools: {e}")

    async def call_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call an MCP tool.
        
        Args:
            tool_name: Name of the tool to call
            args: Arguments for the tool
            
        Returns:
            Tool response or error dict
        """
        if not self.is_connected:
            return {"error": "MCP not connected"}
        
        try:
            import httpx
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.server_url}/tool/{tool_name}",
                    json={
                        "organization": self.org,
                        "project": self.project,
                        **args
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": f"Tool call failed: {response.status_code}"}
                    
        except Exception as e:
            logger.error(f"[MCP] Tool call '{tool_name}' failed: {str(e)}")
            return {"error": str(e)}

    async def get_work_items(self) -> Dict[str, Any]:
        """Fetch work items using MCP."""
        return await self.call_tool("azure_get_work_items", {})

    async def get_sprints(self) -> Dict[str, Any]:
        """Fetch sprints/iterations using MCP."""
        return await self.call_tool("azure_get_iterations", {})

    async def get_builds(self) -> Dict[str, Any]:
        """Fetch builds using MCP."""
        return await self.call_tool("azure_get_builds", {})

    async def get_repositories(self) -> Dict[str, Any]:
        """Fetch repositories using MCP."""
        return await self.call_tool("azure_get_repositories", {})

    async def get_pull_requests(self) -> Dict[str, Any]:
        """Fetch pull requests using MCP."""
        return await self.call_tool("azure_get_pull_requests", {})

    async def disconnect(self):
        """Close MCP connection."""
        self.is_connected = False
        logger.info("[MCP] Disconnected from Azure MCP server")


# Singleton for MCP connector
_mcp_connector: Optional[AzureMCPConnector] = None


async def get_mcp_connector() -> AzureMCPConnector:
    """Get or create MCP connector instance."""
    global _mcp_connector
    
    if _mcp_connector is None:
        _mcp_connector = AzureMCPConnector()
        await _mcp_connector.connect()
    
    return _mcp_connector


if __name__ == "__main__":
    """Test MCP connector."""
    
    async def test():
        connector = await get_mcp_connector()
        
        if connector.is_connected:
            print("\n✓ MCP connected!")
            print(f"Available tools: {connector.available_tools}")
            
            # Test fetching data
            work_items = await connector.get_work_items()
            print(f"\nWork Items: {json.dumps(work_items, indent=2)[:200]}")
        else:
            print("\n✗ MCP not connected")
    
    asyncio.run(test())
