"""
SDLC Intelligence - Professional Streamlit Dashboard
Run: streamlit run app.py
"""

import streamlit as st
import os
import sys
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Add paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
agents_dir = os.path.join(current_dir, 'agents')
sys.path.insert(0, agents_dir)

# Imports
try:
    from graph import SDLCMultiAgentGraph
    GRAPH_AVAILABLE = True
except ImportError as e:
    GRAPH_AVAILABLE = False

try:
    from project_config import ProjectRegistry
    PROJECT_CONFIG_AVAILABLE = True
except ImportError:
    PROJECT_CONFIG_AVAILABLE = False

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SDLC Intelligence",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.user-msg {
    background: #1e3a5f;
    color: #e8f4ff;
    padding: 12px 16px;
    border-radius: 12px 12px 4px 12px;
    margin: 8px 0;
    margin-left: 20%;
    border-left: 3px solid #2563eb;
    font-size: 14px;
}
.ai-msg {
    background: #1a1f2e;
    color: #e2e8f0;
    padding: 16px 20px;
    border-radius: 4px 12px 12px 12px;
    margin: 8px 0;
    margin-right: 10%;
    border-left: 4px solid #10b981;
    font-size: 14px;
    line-height: 1.7;
}
.thinking-box {
    background: #0f1923;
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 10px;
    font-size: 12px;
    color: #64748b;
    font-family: monospace;
}
.thinking-arrow { color: #10b981; font-weight: bold; }
.agent-pill {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 600;
    margin: 2px;
}
.pill-azure  { background: #1d4ed8; color: white; }
.pill-github { background: #374151; color: white; }
.pill-docker { background: #0369a1; color: white; }
.pill-synth  { background: #7c3aed; color: white; }
.pill-ai     { background: #065f46; color: white; }
.stat-box {
    background: #1a1f2e;
    border: 1px solid #2d3748;
    border-radius: 10px;
    padding: 14px;
    text-align: center;
    margin: 4px 0;
}
.stat-num { font-size: 28px; font-weight: 700; color: #10b981; }
.stat-lbl { font-size: 11px; color: #64748b; margin-top: 2px; }
.tool-row {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 5px 0;
    font-size: 13px;
    color: #94a3b8;
}
.dot-green { color: #10b981; font-size: 10px; }
.quick-btn {
    background: #1a1f2e;
    border: 1px solid #2d3748;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 12px;
    color: #94a3b8;
    cursor: pointer;
    margin: 3px;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────
if "graph" not in st.session_state:
    if GRAPH_AVAILABLE:
        try:
            st.session_state.graph = SDLCMultiAgentGraph()
            st.session_state.graph_ok = True
        except Exception as e:
            st.session_state.graph = None
            st.session_state.graph_ok = False
    else:
        st.session_state.graph = None
        st.session_state.graph_ok = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "user_type" not in st.session_state:
    st.session_state.user_type = "developer"

if "active_project" not in st.session_state:
    if PROJECT_CONFIG_AVAILABLE:
        try:
            reg = ProjectRegistry()
            st.session_state.active_project = reg.get_active_project()
        except Exception:
            st.session_state.active_project = None
    else:
        st.session_state.active_project = None

# ─────────────────────────────────────────────────────────────
# RESPONSE EXTRACTION  ← THE CORE FIX
# ─────────────────────────────────────────────────────────────

def extract_answer(result) -> str:
    """
    Extract clean answer from graph result.
    
    Graph.invoke() returns:
    {
        "question": "...",
        "answer": "final answer string here",   ← this is what we want
        "metadata": {...}
    }
    
    But _compose_answer_node sometimes builds:
    "[Azure] {'analysis': {'answer': 'real text'}}"
    
    This function handles both cases.
    """
    if result is None:
        return "No response received."

    # ── Case 1: proper graph output dict with 'answer' key ──
    if isinstance(result, dict):
        raw = result.get("answer", "")

        # If answer is a clean string (no dict patterns) → return as-is
        if isinstance(raw, str) and raw and not raw.startswith("["):
            return raw

        # If answer has [Azure]/[GitHub] prefix with embedded dict → parse it
        if isinstance(raw, str) and raw.startswith("["):
            return _parse_prefixed_string(raw)

        # Try other keys
        if result.get("final_answer"):
            return str(result["final_answer"])

        synthesis = result.get("synthesis_result") or result.get("synthesis")
        if synthesis and isinstance(synthesis, dict):
            return synthesis.get("answer", str(synthesis))

        # Try agent result keys
        for key in ["azure_result", "github_result", "docker_result"]:
            val = result.get(key)
            if val and isinstance(val, dict):
                analysis = val.get("analysis", {})
                if isinstance(analysis, dict) and analysis.get("answer"):
                    return str(analysis["answer"])

        if raw:
            return str(raw)

        return str(result)

    # ── Case 2: plain string ──
    if isinstance(result, str):
        if result.startswith("["):
            return _parse_prefixed_string(result)
        return result

    return str(result)


def _parse_prefixed_string(raw: str) -> str:
    import re, ast

    # Remove [Tag] prefix like [Azure], [GitHub]
    cleaned = re.sub(r'^\[.*?\]\s*', '', raw.strip())

    # Try ast.literal_eval on the whole thing
    try:
        parsed = ast.literal_eval(cleaned)
        if isinstance(parsed, dict):
            # analysis -> answer (most common case)
            analysis = parsed.get("analysis", {})
            if isinstance(analysis, dict) and analysis.get("answer"):
                return str(analysis["answer"])
            # direct answer key
            if parsed.get("answer"):
                return str(parsed["answer"])
            # synthesis -> answer
            synthesis = parsed.get("synthesis", {})
            if isinstance(synthesis, dict) and synthesis.get("answer"):
                return str(synthesis["answer"])
    except Exception:
        pass

    # If ast fails — the string is truncated ([:300] cut it)
    # Try to find answer value with a broad regex
    patterns = [
        r"'answer':\s*'(.*?)(?='[,}]|\Z)",
        r'"answer":\s*"(.*?)(?="[,}]|\Z)',
        r"'answer':\s*'(.+)",
        r'"answer":\s*"(.+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, cleaned, re.DOTALL)
        if match:
            text = match.group(1)
            text = text.replace("\\n", "\n").replace("\\'", "'")
            # Remove trailing quote if present
            if text.endswith("'") or text.endswith('"'):
                text = text[:-1]
            return text.strip()

    return cleaned

def extract_agents(result) -> list:
    """Extract list of agents used from result."""
    if not isinstance(result, dict):
        return ["AI Agent"]

    # From metadata
    meta = result.get("metadata", {})
    agents_called = meta.get("agents_called", [])
    if agents_called:
        mapping = {
            "azure": "Azure Agent",
            "github": "GitHub Agent",
            "docker": "Docker Agent",
            "synthesizer": "Synthesizer",
        }
        return [mapping.get(a, a.title()) for a in agents_called]

    # Detect from result keys
    agents = []
    if result.get("azure_result"):   agents.append("Azure Agent")
    if result.get("github_result"):  agents.append("GitHub Agent")
    if result.get("docker_result"):  agents.append("Docker Agent")
    if result.get("synthesis_result"): agents.append("Synthesizer")

    return agents if agents else ["AI Agent"]


def get_agent_pill_html(agent: str) -> str:
    cls_map = {
        "Azure Agent":  "pill-azure",
        "GitHub Agent": "pill-github",
        "Docker Agent": "pill-docker",
        "Synthesizer":  "pill-synth",
    }
    cls = cls_map.get(agent, "pill-ai")
    return f"<span class='agent-pill {cls}'>{agent}</span>"


def get_thinking_html(agents: list, question: str) -> str:
    lines = ["<div class='thinking-box'>"]
    lines.append("<span class='thinking-arrow'>⟳</span> Routing question to agents...<br>")
    for a in agents:
        lines.append(f"<span class='thinking-arrow'>→</span> {a}: fetching data...<br>")
    lines.append("</div>")
    return "".join(lines)


# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
h1, h2 = st.columns([3, 1])
with h1:
    st.title("🤖 SDLC Intelligence")
    st.caption("AI-powered project insights — GitHub · Azure DevOps · Docker")
with h2:
    if st.session_state.graph_ok:
        st.success("● Connected")
    else:
        st.warning("● Demo Mode")

st.divider()

# ─────────────────────────────────────────────────────────────
# MAIN LAYOUT
# ─────────────────────────────────────────────────────────────
left, right = st.columns([7, 3])

# ═══════════════════════════════════════════════════════════
# LEFT — CHAT
# ═══════════════════════════════════════════════════════════
with left:

    # Role selector
    r1, r2, r3 = st.columns(3)
    with r1:
        if st.button("👨‍💻 Developer",
                     type="primary" if st.session_state.user_type == "developer" else "secondary",
                     use_container_width=True):
            st.session_state.user_type = "developer"
            st.rerun()
    with r2:
        if st.button("📊 Project Manager",
                     type="primary" if st.session_state.user_type == "pm" else "secondary",
                     use_container_width=True):
            st.session_state.user_type = "pm"
            st.rerun()
    with r3:
        if st.button("🏢 Tech Lead",
                     type="primary" if st.session_state.user_type == "tech_lead" else "secondary",
                     use_container_width=True):
            st.session_state.user_type = "tech_lead"
            st.rerun()

    st.divider()

    # ── Chat history ──
    st.markdown("#### 💬 Conversation")
    chat_area = st.container(height=420, border=True)

    with chat_area:
        if not st.session_state.messages:
            st.markdown(
                "<div style='text-align:center;color:#4a5568;padding:40px 0;'>"
                "💭 Ask a question to get started</div>",
                unsafe_allow_html=True
            )
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(
                    f"<div class='user-msg'>🧑 {msg['content']}</div>",
                    unsafe_allow_html=True
                )
            else:
                agents = msg.get("agents_used", [])
                thinking = get_thinking_html(agents, msg["content"])
                pills    = "".join(get_agent_pill_html(a) for a in agents)
                ts       = msg.get("timestamp", "")[:16].replace("T", " ")

                with st.expander("🔍 Agent thinking", expanded=False):
                    st.markdown(thinking, unsafe_allow_html=True)

                st.markdown(
                    f"<div class='ai-msg'>{msg['content']}"
                    f"<div style='margin-top:12px;'>{pills}</div>"
                    f"<div style='font-size:10px;color:#4a5568;margin-top:6px;'>{ts}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )

    # ── Input ──
    st.markdown("#### Ask a Question")
    inp_col, btn_col = st.columns([85, 15])
    with inp_col:
        user_q = st.text_input(
            "q",
            value="",
            label_visibility="collapsed",
            placeholder="e.g. What work items are in Sprint 1?",
            key="main_input"
        )
    with btn_col:
        ask = st.button("Ask →", type="primary", use_container_width=True)

    c1, c2 = st.columns([1, 5])
    with c1:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # ── Process question ──
    if ask and user_q.strip():
        question = user_q.strip()

        st.session_state.messages.append({
            "role": "user",
            "content": question,
            "timestamp": datetime.now().isoformat()
        })

        with st.spinner("🤔 Agents working..."):
            try:
                if st.session_state.graph_ok:
                    raw_result = st.session_state.graph.invoke(
                        question,
                        user_type=st.session_state.user_type
                    )
                    import json
                    st.write("DEBUG:", str(raw_result)[:500])
                    clean = extract_answer(raw_result)
                    agents = extract_agents(raw_result)
                else:
                    # Demo mode
                    clean = f"""**Sprint 1 (Apr 1 → Apr 14) — 10 work items**

**8 New items:**
- [Epic] Core Agent Infrastructure
- [Epic] Platform Integrations
- [Feature] GitHub Integration
- [PBI] As a developer I can ask what PRs are open
- [PBI] As a PM I can ask what is in the current sprint

**2 To Do:**
- [Task] Build Azure DevOps connector — REST API wrapper
- [Task] Build GitHub connector — REST API wrapper

**⚠️ 2 open bugs:**
- Azure DevOps profile endpoint returns 401 (Medium)
- Docker registry returns empty repos (Low)

*Demo mode — connect graph for live data.*"""
                    agents = ["Azure Agent", "GitHub Agent", "Synthesizer"]

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": clean,
                    "agents_used": agents,
                    "timestamp": datetime.now().isoformat()
                })

            except Exception as e:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"❌ Error: {str(e)}",
                    "agents_used": [],
                    "timestamp": datetime.now().isoformat()
                })

        st.rerun()

# ═══════════════════════════════════════════════════════════
# RIGHT — PROJECT PANEL
# ═══════════════════════════════════════════════════════════
with right:
    st.markdown("### 📋 Project")

    proj = st.session_state.active_project
    pname  = proj.name          if proj else "SDLC-Agentic-Workflow"
    aorg   = proj.azure_org     if proj else "VedPawar0302"
    aproj  = proj.azure_project if proj else "SDLC-Agentic-Workflow-V2"
    ghown  = proj.github_owner  if proj else "BukkaSanjay-Stackular"
    ghrepo = proj.github_repo   if proj else "SDLC-Agentic-Workflow"
    docker = proj.docker_namespace if proj else "sanjaystackular"

    st.markdown(f"**{pname}**")
    st.caption("Active development project")

    st.divider()
    st.markdown("### 🎯 Current Sprint")
    st.markdown("**Sprint 1**")
    st.caption("Apr 1 → Apr 14, 2026")

    progress = 2 / 10
    st.progress(progress, text=f"{int(progress*100)}% complete")

    st.divider()
    st.markdown("### 🔗 Connected Tools")
    tools = ["GitHub", "Azure DevOps", "Docker Hub", "Azure Container Registry"]
    for t in tools:
        st.markdown(
            f"<div class='tool-row'><span class='dot-green'>●</span> {t}</div>",
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown("### 📊 Quick Stats")

    s1, s2 = st.columns(2)
    with s1:
        st.markdown("<div class='stat-box'><div class='stat-num'>14</div><div class='stat-lbl'>Work Items</div></div>", unsafe_allow_html=True)
    with s2:
        st.markdown("<div class='stat-box'><div class='stat-num'>10</div><div class='stat-lbl'>In Sprint</div></div>", unsafe_allow_html=True)

    s3, s4 = st.columns(2)
    with s3:
        st.markdown("<div class='stat-box'><div class='stat-num' style='color:#ef4444'>2</div><div class='stat-lbl'>Open Bugs</div></div>", unsafe_allow_html=True)
    with s4:
        st.markdown("<div class='stat-box'><div class='stat-num' style='color:#f59e0b'>1</div><div class='stat-lbl'>Open PRs</div></div>", unsafe_allow_html=True)

    st.divider()
    st.markdown("### ⚙️ Config")
    st.code(
        f"GitHub : {ghown}/{ghrepo}\n"
        f"Azure  : {aorg}/{aproj}\n"
        f"Docker : {docker}",
        language="yaml"
    )

# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.divider()
st.caption("🚀 SDLC Intelligence · LangGraph + GPT-4o-mini · GitHub · Azure DevOps · Docker")