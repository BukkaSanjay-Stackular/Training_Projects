#!/usr/bin/env python3
"""
Test script to verify Azure MCP and REST connector setup.

Run this to diagnose which connectors are available and working.

Usage:
    python test_mcp_setup.py

Output:
    - REST connector status (always available)
    - MCP connector availability
    - Data fetch test for each
    - Recommendations
"""

import os
import sys
import json
import asyncio
import logging
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s [%(name)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Add agents directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

load_dotenv()


def test_rest_connector():
    """Test REST connector availability."""
    print("\n" + "="*70)
    print("TEST 1: REST Connector")
    print("="*70)
    
    try:
        from connectors.azure import AzureDevOpsConnector
        
        org = os.getenv("AZURE_DEVOPS_ORG")
        project = os.getenv("AZURE_DEVOPS_PROJECT")
        
        if not org or not project:
            print("❌ FAILED: AZURE_DEVOPS_ORG or AZURE_DEVOPS_PROJECT not set")
            return False
        
        connector = AzureDevOpsConnector(org=org, project=project)
        
        print(f"✓ REST Connector initialized")
        print(f"  Organization: {org}")
        print(f"  Project: {project}")
        
        # Try a simple API call
        print("\n  Testing API call: get_project()...")
        result = connector.get_project()
        
        if "error" in result:
            print(f"  ❌ API call failed: {result['error']}")
            return False
        
        project_name = result.get("name", "Unknown")
        print(f"  ✓ API call successful!")
        print(f"  Project name: {project_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        return False


async def test_mcp_connector():
    """Test MCP connector availability."""
    print("\n" + "="*70)
    print("TEST 2: MCP Connector")
    print("="*70)
    
    mcp_url = os.getenv("AZURE_MCP_SERVER_URL")
    
    if not mcp_url:
        print("⚠ MCP_SERVER_URL not configured")
        print("  Recommendation: Set AZURE_MCP_SERVER_URL in .env to enable MCP")
        return None  # Not available, but not failed
    
    try:
        from connectors.mcp_azure import AzureMCPConnector
        
        org = os.getenv("AZURE_DEVOPS_ORG")
        project = os.getenv("AZURE_DEVOPS_PROJECT")
        
        print(f"  MCP Server URL: {mcp_url}")
        print(f"  Organization: {org}")
        print(f"  Project: {project}")
        
        connector = AzureMCPConnector(
            server_url=mcp_url,
            org=org,
            project=project
        )
        
        print("\n  Attempting to connect...")
        connected = await connector.connect()
        
        if not connected:
            print("  ❌ Failed to connect to MCP server")
            print(f"  Check: Is MCP server running at {mcp_url}?")
            await connector.disconnect()
            return False
        
        print("  ✓ Connected to MCP server!")
        
        # Test tool call
        print("\n  Testing MCP tool: get_work_items...")
        result = await connector.get_work_items()
        
        if isinstance(result, dict) and "error" in result:
            print(f"  ⚠ Tool call failed: {result['error']}")
            await connector.disconnect()
            return False
        
        print("  ✓ MCP tool call successful!")
        
        await connector.disconnect()
        return True
        
    except ImportError as e:
        print(f"⚠ MCP library not available: {str(e)}")
        print("  Recommendation: pip install httpx mcp")
        return None
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        return False


async def test_agent_initialization():
    """Test Azure Agent with hybrid connector support."""
    print("\n" + "="*70)
    print("TEST 3: Azure Agent Initialization")
    print("="*70)
    
    try:
        from agents.azure_agent import AzureAgent
        
        print("  Initializing Azure Agent with MCP support...")
        agent = AzureAgent(use_mcp=True)
        
        mcp_status = "enabled" if agent.use_mcp else "disabled"
        print(f"  ✓ Agent initialized")
        print(f"  MCP support: {mcp_status}")
        print(f"  REST connector: always available")
        
        if agent.mcp_available:
            print(f"  MCP status: ✓ Connected")
        else:
            print(f"  MCP status: ⚠ Not available (will use REST)")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        return False


def print_summary(rest_ok, mcp_ok, agent_ok):
    """Print test summary and recommendations."""
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    print("\nConnector Status:")
    print(f"  REST Connector: {'✓ OK' if rest_ok else '❌ FAILED'}")
    print(f"  MCP Connector: {('✓ OK' if mcp_ok else '❌ FAILED') if mcp_ok is not None else '⚠ NOT CONFIGURED'}")
    print(f"  Azure Agent: {'✓ OK' if agent_ok else '❌ FAILED'}")
    
    print("\nRecommendations:")
    
    if not rest_ok:
        print("  🔴 CRITICAL: REST connector failed!")
        print("     - Check AZURE_DEVOPS credentials in .env")
        print("     - Verify AZURE_DEVOPS_ORG and AZURE_DEVOPS_PROJECT are correct")
        return False
    
    if mcp_ok is None:
        print("  🟡 INFO: MCP not configured")
        print("     - To enable MCP, set AZURE_MCP_SERVER_URL in .env")
        print("     - System will use REST API (which is working)")
    elif mcp_ok:
        print("  🟢 Great! MCP is working")
        print("     - System will use MCP when available, REST as fallback")
    else:
        print("  🟡 WARNING: MCP configured but not working")
        print("     - Check if MCP server is running at the configured URL")
        print("     - System will use REST API (which is working)")
    
    print("\nNext Steps:")
    print("  1. Run: streamlit run app.py")
    print("  2. Ask a question about Azure DevOps")
    print("  3. Check logs to see which connector was used")
    print("  4. Data source will be shown in response metadata")
    
    return True


async def main():
    """Run all tests."""
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║              Azure MCP/REST Connector Setup Test                 ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    
    # Test REST
    rest_ok = test_rest_connector()
    
    # Test MCP
    mcp_ok = await test_mcp_connector()
    
    # Test Agent
    agent_ok = await test_agent_initialization()
    
    # Print summary
    print_summary(rest_ok, mcp_ok, agent_ok)


if __name__ == "__main__":
    asyncio.run(main())
