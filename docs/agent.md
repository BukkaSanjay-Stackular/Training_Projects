# Agent Orchestration POC

## Overview
This project demonstrates an agent-based orchestration system for SDLC using LangGraph and Ollama.

## Flow
User Story -> PM Agent -> Story Governance Agent -> Analyzer -> Delivery Planner -> Router -> Team Agents -> Finalize

## Agents
- PM Agent: Refines requirements
- Story Governance Agent: Scores story quality and checks DoR readiness
- Analyzer: Classifies task
- Delivery Planner: Creates sprint-ready tasks, risk level, and dependencies
- Router: Decides agents
- Team Agents: Generate outputs
- Finalize: Aggregates all outputs into one structured result

## Tech Stack
- LangGraph
- Ollama (qwen3:4b)
- Streamlit

## Purpose
To demonstrate how AI agents can automate task distribution in SDLC.

## Azure User Story Input
The app is aligned to Azure-style story fields:
- Title
- Description
- Acceptance Criteria

## How Companies Can Use This
- Standardize intake: Product requests are converted into a consistent user story + acceptance criteria format.
- Faster triage: Analyzer classifies requests quickly and routes work to the right teams.
- Parallel planning: Frontend, Backend, Design, and QA plans can be generated in one workflow run.
- Better handoffs: Structured outputs reduce ambiguity between teams.
- POC to production path: Add authentication, persistent logs, and integration with Jira/GitHub after validation.

## Fast Execution Notes
- Prompts are intentionally short.
- Model output size is limited for speed.
- No database or external cloud dependencies are used.

## Run Instructions
1. Install dependencies.
2. Start Ollama and pull model:
   - `ollama pull qwen3:4b`
3. Run Streamlit app:
   - `streamlit run main.py`
