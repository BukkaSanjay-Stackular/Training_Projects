"""
SDLC Intelligence - FastAPI Backend Server

Modern web interface for the SDLC Agentic Workflow system.

Requirements:
    uv add fastapi uvicorn python-multipart

Run:
    uvicorn server:app --reload --port 8000

Then open: http://localhost:8000
"""

import os
import sys
import json
import asyncio
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Load environment variables
load_dotenv()

# Add agents directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
agents_dir = os.path.join(current_dir, 'agents')
sys.path.insert(0, agents_dir)

# Try to import the graph
try:
    from graph import SDLCMultiAgentGraph
except ImportError:
    # Fallback if not found
    SDLCMultiAgentGraph = None


# Initialize FastAPI app
app = FastAPI(
    title="SDLC Intelligence",
    description="AI-powered project insights for SDLC workflows",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the agent graph
graph = None
try:
    if SDLCMultiAgentGraph:
        print("[*] Initializing SDLC Multi-Agent Graph...")
        graph = SDLCMultiAgentGraph()
        print("[OK] Graph initialized successfully")
    else:
        print("[!] SDLCMultiAgentGraph not available, running in demo mode")
except Exception as e:
    print(f"[!] Warning: Could not initialize graph: {str(e)}")
    print("[!] Running in demo mode - responses will be from mock data")


# ============================================================================
# REQUEST MODELS
# ============================================================================

class AskQuestionRequest(BaseModel):
    """Request model for asking questions"""
    question: str
    user_type: Optional[str] = "Developer"


# ============================================================================
# STATIC FILES SERVING
# ============================================================================

static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health")
async def health() -> Dict[str, Any]:
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "SDLC Intelligence",
        "graph_initialized": graph is not None,
    }


@app.get("/project")
async def get_project() -> Dict[str, Any]:
    """Get current project information."""
    return {
        "project_name": os.getenv("AZURE_DEVOPS_PROJECT", "SDLC-Agentic-Workflow-V2"),
        "organization": os.getenv("AZURE_DEVOPS_ORG", "VedPawar0302"),
        "github_repo": "BukkaSanjay-Stackular/SDLC-Agentic-Workflow",
        "docker_registry": "sanjaystackular",
        "sprint": "Sprint 1",
        "sprint_dates": "Apr 1 - Apr 14, 2026",
        "total_work_items": 14,
        "open_bugs": 2,
        "integrations": ["GitHub", "Azure DevOps", "Docker"],
        "last_updated": "2026-04-01",
    }


@app.post("/ask")
async def ask_question(request: AskQuestionRequest) -> Dict[str, Any]:
    """
    Ask the SDLC agent a question.
    
    Args:
        request: Question request with question text and user type
    
    Returns:
        Dictionary with agent responses and metadata
    """
    question = request.question
    user_type = request.user_type
    
    if not question or not question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )
    
    try:
        print(f"\n[API] Question from {user_type}: {question}")
        
        # If graph is not initialized, provide demo responses
        if not graph:
            print("[DEMO] Providing demo response (graph not initialized)")
            
            demo_responses = {
                "azure": {
                    "analysis": {
                        "answer": f"[DEMO MODE] Azure DevOps shows 14 total work items. Sprint 1 has 10 items, with 8 new and 2 in-progress. No recent builds detected. All integrations connected and operational."
                    }
                },
                "synthesizer": "Based on the latest project data, your SDLC-Agentic-Workflow-V2 project is progressing well. Sprint 1 is currently active with 10 work items being tracked. The dev team is focused on building core agent infrastructure and platform integrations. [DEMO: Full AI insights would appear here when graph is initialized]"
            }
            
            return {
                "success": True,
                "question": question,
                "user_type": user_type,
                "responses": demo_responses,
                "timestamp": str(asyncio.get_event_loop().time()),
                "mode": "demo"
            }
        
        # Run the graph to get responses from all agents
        results = await asyncio.to_thread(
            lambda: graph.invoke(question, user_type)
        )
        
        # Parse results
        if isinstance(results, dict):
            return {
                "success": True,
                "question": question,
                "user_type": user_type,
                "responses": results,
                "timestamp": str(asyncio.get_event_loop().time()),
                "mode": "live"
            }
        else:
            return {
                "success": True,
                "question": question,
                "user_type": user_type,
                "responses": {"synthesizer": str(results)},
                "timestamp": str(asyncio.get_event_loop().time()),
                "mode": "live"
            }
            
    except Exception as e:
        print(f"[ERROR] Failed to process question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@app.get("/")
async def root():
    """Serve the main HTML page."""
    index_file = Path(__file__).parent / "static" / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    else:
        return {"message": "SDLC Intelligence API - Open http://localhost:8000/static/"}


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
    }


if __name__ == "__main__":
    import uvicorn
    
    print("=" * 70)
    print("SDLC Intelligence - Starting Server")
    print("=" * 70)
    print("[*] Backend will be available at http://localhost:8000")
    print("[*] API docs available at http://localhost:8000/docs")
    print("[*] Press Ctrl+C to stop the server")
    print("=" * 70)
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
