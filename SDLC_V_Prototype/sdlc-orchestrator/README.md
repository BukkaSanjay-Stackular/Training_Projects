# SDLC AI Orchestrator

Transform a Statement of Work into a full software project in minutes.

## What it does
1. **Analyzes** your SOW with AI to extract features and requirements
2. **Designs** UI screens automatically using Claude AI
3. **Generates** user stories and pushes them to Azure DevOps
4. **Scaffolds** production React + Node.js code matching the designs
5. **Writes and runs** Playwright E2E tests for every user story

## Setup (5 minutes)

```bash
git clone <repo>
cd sdlc-orchestrator
npm run setup
# Edit .env with your keys
npm run dev
```

Open http://localhost:5173

## Requirements
- Node.js 20+
- Anthropic API key (claude.ai account -> API keys)
- Azure DevOps account (free at dev.azure.com)

## Environment Variables
See .env.example for all required variables.

## Azure DevOps PAT Setup
- Go to https://dev.azure.com -> User Settings -> Personal Access Tokens
- Create token with scopes: Work Items (Read & Write), Code (Read)
- Free tier supports unlimited work items
