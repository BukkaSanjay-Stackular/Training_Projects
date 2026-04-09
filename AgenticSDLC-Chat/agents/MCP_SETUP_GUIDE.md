"""
Azure MCP Integration Setup Guide

This guide helps you set up Model Context Protocol (MCP) integration with Azure DevOps.
The system supports both MCP and REST, with automatic fallback.

=== QUICK START ===

1. If you DON'T have an Azure MCP server:
   - Leave AZURE_MCP_SERVER_URL empty in .env
   - The system will automatically use REST API
   
2. If you DO have an Azure MCP server:
   - Set AZURE_MCP_SERVER_URL in .env
   - Install optional MCP packages: pip install httpx mcp
   - Run the app normally

=== SETUP OPTIONS ===

OPTION 1: Use Manager's Azure MCP Server (Recommended)
--------------------------------------------------
If your manager provides an Azure MCP server endpoint:

1. Get the server URL from your manager (e.g., http://azure-mcp.company.com:3000)
2. Add to .env:
   AZURE_MCP_SERVER_URL=http://your-server-url:3000

3. Install optional dependencies:
   pip install httpx mcp

4. Run the app:
   streamlit run app.py

The system will:
- Try to connect to MCP server
- If successful: Use MCP for data fetching
- If failed: Automatically fallback to REST API
- Log which connector is being used


OPTION 2: Local Azure MCP Server Setup
-----------------------------------------
If you want to run a local MCP server for testing:

1. Install Node.js (if not already installed)

2. Install Azure MCP package:
   npm install -g @modelcontextprotocol/server-azure

3. Start the server:
   npx @modelcontextprotocol/server-azure

4. Update .env:
   AZURE_MCP_SERVER_URL=http://localhost:3000

5. Install Python MCP dependencies:
   pip install httpx mcp

6. Run the app:
   streamlit run app.py


OPTION 3: Use REST Only (Default if no MCP)
----------------------------------------------
If MCP is not available:

1. Leave AZURE_MCP_SERVER_URL empty or commented out

2. Install dependencies:
   pip install -r requirements.txt

3. Run the app:
   streamlit run app.py

The system will use REST API for all Azure DevOps calls.


=== TROUBLESHOOTING ===

Q: Service shows "MCP not available, will use REST only"
A: This is normal. Either:
   - MCP_SERVER_URL is not configured
   - MCP server is not running
   - Network connection issue
   → Check the logs for details
   → System automatically falls back to REST

Q: I want to force REST only
A: Set in .env:
   AZURE_MCP_SERVER_URL=

Q: MCP connection is working but API returns empty results
A: MCP tools might have different response format
   - Check the logs for actual MCP response structure
   - Report to manager who maintains the MCP server

Q: Which connector is being used?
A: Check logs during startup:
   [AZURE] Using connectors: MCP=enabled/disabled, REST=always

   Or look at response: raw_data._source will show "MCP" or "REST"


=== HYBRID BEHAVIOR ===

The system uses BOTH MCP and REST intelligently:

Current Implementation:
- REST: Always loaded (primary)
- MCP: Tries to load if configured (secondary)

Behavior:
- For each data fetch, tries MCP first
- If MCP succeeds → uses MCP result
- If MCP fails → falls back to REST automatically
- No failures - always gets data!

Future Enhancements:
- [ ] Parallel fetch (MCP and REST concurrently)
- [ ] Response caching
- [ ] Performance comparison logging
- [ ] User-configurable priority


=== MONITORING ===

After startup, check logs for connector status:

Good (MCP enabled):
[AZURE] ✓ MCP connector initialized and connected
[AZURE] Using connectors: MCP=enabled, REST=always

Good (MCP disabled, REST only):
[AZURE] ⚠ MCP not available, will use REST only
[AZURE] Using connectors: MCP=disabled, REST=always

Per-request logs show data source:
[AZURE] ✓ Data sources used: {'REST'}
[AZURE] ✓ Data sources used: {'MCP'}

=== INSTALLED PACKAGES ===

After running: pip install -r requirements.txt

Core:
- requests (REST API calls)
- langgraph (workflow orchestration)
- python-dotenv (environment config)

Optional for MCP:
- httpx (MCP HTTP client)
- mcp (Model Context Protocol)

Optional for Streamlit UI:
- streamlit (web interface)

Verify installation:
python -c "import httpx, mcp" 2>/dev/null && echo "MCP packages installed" || echo "MCP packages not installed"


=== ENVIRONMENT VARIABLES REFERENCE ===

Required:
PROJECT NAME                    | VALUE                          | DESCRIPTION
AZURE_DEVOPS_ORG               | VedPawar0302                   | Azure organization
AZURE_DEVOPS_PROJECT           | SDLC-Agentic-Workflow-V2       | Azure project name
AZURE_DEVOPS_TOKEN             | <PAT token>                    | Azure DevOps PAT
OPENROUTER_API_KEY             | sk-or-v1-...                   | LLM provider API key

MCP Configuration (Optional):
AZURE_MCP_SERVER_URL           | http://localhost:3000          | MCP server endpoint
AZURE_MCP_AUTH_TOKEN           | <optional>                     | MCP server auth token
AZURE_MCP_START_COMMAND        | npx @modelcontextprotocol...   | Command to start MCP


=== NEXT STEPS ===

1. Review logs to confirm connector status
2. Ask a test question in Streamlit app
3. Check which data source was used
4. If MCP issues, share logs with manager
5. System will gracefully fall back to REST


=== REFERENCE ===

Azure DevOps REST API: https://learn.microsoft.com/en-us/rest/api/azure/devops/
MCP Documentation: https://modelcontextprotocol.io/
OpenRouter (LLM): https://openrouter.ai/


Last Updated: April 3, 2026
"""

# This is a documentation file - no code execution
if __name__ == "__main__":
    print(__doc__)
