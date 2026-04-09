# SDLC Intelligence - Web Dashboard

Modern, professional web frontend for the SDLC Agentic Workflow system.

## Overview

**SDLC Intelligence** is a full-stack web application that provides real-time AI-powered insights about your software development project. It integrates with GitHub, Azure DevOps, and Docker to give developers, project managers, and tech leads a unified view of project health and progress.

### Key Features

✨ **Beautiful Dark Theme Dashboard** - Professional UI with real-time updates
   
🤖 **Multi-Agent Backend** - Powered by LangGraph + Claude AI

📊 **Role-Based Views** - Developer, Project Manager, Tech Lead perspectives

💬 **Chat Interface** - Ask natural language questions about your project

🔗 **Multi-Integration** - GitHub, Azure DevOps, Docker data sources

## File Structure

```
agents/
├── server.py              ← FastAPI backend (start here)
├── static/
│   ├── index.html         ← Main UI dashboard
│   ├── style.css          ← Professional dark theme
│   └── app.js             ← Frontend logic
└── agents/
    ├── graph.py           ← Multi-agent orchestration
    ├── azure_agent.py     ← Azure DevOps integration
    ├── github_agent.py    ← GitHub integration
    └── docker_agent.py    ← Docker integration
```

## Installation & Setup

### Step 1: Install Dependencies

Navigate to the agents directory and install required packages:

```bash
cd agents
uv add fastapi uvicorn python-multipart
```

Or if you prefer pip:

```bash
pip install fastapi uvicorn python-multipart
```

### Step 2: Ensure Environment Variables

Make sure your `.env` file in the workspace root contains:

```
AZURE_DEVOPS_TOKEN=<your_token>
AZURE_DEVOPS_ORG=VedPawar0302
AZURE_DEVOPS_PROJECT=SDLC-Agentic-Workflow-V2
GITHUB_TOKEN=<your_token>
DOCKER_USERNAME=<your_username>
DOCKER_PASSWORD=<your_password>
OPENROUTER_API_KEY=<your_key>
```

### Step 3: Run the Server

From the agents directory:

```bash
uvicorn server:app --reload --port 8000
```

The server will start at: **http://localhost:8000**

### Step 4: Open in Browser

Simply navigate to:

```
http://localhost:8000
```

The dashboard will load automatically!

## Usage Guide

### 1. Select Your Role
Choose between Developer, Project Manager, or Tech Lead to get personalized insights.

### 2. Ask Questions
- Use quick question buttons for common queries
- Or type custom questions about your project
- The AI analyzes data across all integrated systems

### 3. View Results
- See which agents were called (GitHub, Azure, Docker)
- Get synthesized insights combining multiple data sources
- View project stats in the sidebar

## API Endpoints

### Health Check
```
GET /health
```
Returns server status and graph initialization state.

### Project Information
```
GET /project
```
Returns current sprint, work items count, bugs, and other project stats.

### Ask Question
```
POST /ask
Content-Type: application/json

{
  "question": "What's the sprint status?",
  "user_type": "Developer"
}
```

Returns AI analysis combining insights from multiple agents.

## API Response Format

```json
{
  "success": true,
  "question": "What's the sprint status?",
  "user_type": "Developer",
  "responses": {
    "github": {...},
    "azure": {...},
    "synthesizer": {...}
  },
  "timestamp": "1234567890.123"
}
```

## UI Components

### Header
- Logo and branding
- Project badge showing current project
- Integration status indicators

### User Type Selector
- Developer (👨‍💻) - Code-focused insights
- Project Manager (📊) - Timeline and planning insights
- Tech Lead (🏗️) - Architecture and technical insights

### Quick Questions
Pre-templated questions for common scenarios:
- Sprint status
- Open PRs
- Work items
- Release readiness
- Open bugs
- Health report

### Chat Interface
- User messages on right (blue)
- Agent responses on left (dark card)
- Agent badges showing which services provided data
- Timestamps on all messages
- Loading indicator while processing

### Sidebar
- Sprint information
- Work items count
- Open bugs count
- GitHub repository
- How it works info

### Footer
- Powered by information
- GitHub repository link

## Troubleshooting

### Backend Connection Failed
Make sure the server is running:
```bash
uvicorn server:app --reload --port 8000
```

### Graph Not Initialized
Check that all agent credentials (.env) are set correctly.

### Slow Responses
The first query may take longer as the agents initialize. Subsequent queries are faster.

### No Data Displayed
Verify that your Azure DevOps, GitHub, and Docker credentials are valid in `.env`.

## Development

### Hot Reload
The server runs with `--reload` by default, so changes to `server.py` will reload automatically.

### Frontend Changes
Changes to HTML, CSS, or JavaScript files in the `static/` folder are reflected immediately in the browser.

## Production Deployment

For production, remove the `--reload` flag:

```bash
uvicorn server:app --port 8000 --workers 4
```

## Technical Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Vanilla JavaScript + CSS3
- **AI**: LangGraph + Claude (via OpenRouter)
- **Integrations**: GitHub API, Azure DevOps API, Docker API

## Design Philosophy

The dashboard is designed to be:
- **Intuitive**: No learning curve, ask questions naturally
- **Professional**: Dark theme suitable for enterprise use
- **Responsive**: Works on various screen sizes
- **Fast**: Instant feedback with streaming responses
- **Unified**: Single interface for all project data

## License

Part of the SDLC Agentic Workflow project.

---

**Questions or issues?** Check the GitHub repository or review the logs in the server output.
