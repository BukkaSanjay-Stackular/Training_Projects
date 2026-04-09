# Quick Reference: Exact Changes Needed

## Files to Modify

1. ✏️ **agents/design_agent.py** - Update prompt
2. ✏️ **agents/frontend_agent.py** - Update prompt
3. ✏️ **agents/backend_agent.py** - Update prompt
4. ✏️ **agents/qa_agent.py** - Update prompt
5. ✏️ **graph.py** - Enhance `_team_context()` function
6. ✏️ **graph.py** - Improve output extraction in `finalize_node()`

---

## Change #1: Design Agent Prompt

**File**: `agents/design_agent.py`

**Current** (problematic):
```python
def run_design_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Design Agent. Propose a concise design plan for this request.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "Design Goals: one concrete sentence\n"
        "UI/UX Notes:\n"
        "- concrete note\n"
        "- concrete note\n"
        "Risks: one concrete short note\n\n"
        f"Request: {refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Design Agent")
```

**Fixed** (replace with this):
```python
def run_design_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Design Agent creating UI design for an admin feature.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "Design Goals: [Specific outcome for this feature, e.g., 'Admin can manage items with real-time counter']\n"
        "Screens: [List actual screen names, e.g., 'Admin Dashboard, Item Editor Modal, Confirmation Dialog']\n"
        "Components:\n"
        "- [Actual UI component, e.g., 'Data table with columns for ID, Title, Route, Status']\n"
        "- [Another actual component, e.g., 'Button group with Edit, Disable, Delete actions']\n"
        "User Flow: [Describe interactions, e.g., 'Admin clicks Edit → Modal opens with form → Saves → Table updates']\n"
        "Design Notes: [Specific considerations, e.g., 'Show confirmation before destructive actions']\n\n"
        f"Feature Request:\n{refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Design Agent")
```

---

## Change #2: Frontend Agent Prompt

**File**: `agents/frontend_agent.py`

**Current** (problematic):
```python
def run_frontend_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Frontend Agent. Produce a short implementation plan.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "UI Components:\n"
        "- concrete component\n"
        "- concrete component\n"
        "Client Logic:\n"
        "- concrete logic\n"
        "- concrete logic\n"
        "Done Criteria: one concrete sentence\n\n"
        f"Request: {refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Frontend Agent")
```

**Fixed** (replace with this):
```python
def run_frontend_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Frontend Agent building React/Vue components for an admin panel.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "Components to Build:\n"
        "- [Actual component name and purpose, e.g., 'ItemTable component to display and manage items with pagination']\n"
        "- [Another component, e.g., 'ItemFormModal for create/edit with validation feedback']\n"
        "- [Another component, e.g., 'Counter widget displaying active item count that updates in real-time']\n"
        "State to Manage:\n"
        "- [Specific state variable, e.g., 'items: MenuItem[] (fetched from API, paginated)']\n"
        "- [Another state variable, e.g., 'isLoading: boolean (true during API calls)']\n"
        "- [Another state variable, e.g., 'selectedItem: MenuItem (currently being edited)']\n"
        "API Integration: [List specific endpoints, e.g., 'GET /items, POST /items, PUT /items/:id']\n"
        "Interactions: [Describe flow, e.g., 'Click Add → Open modal with empty form → Submit → POST to API → Refresh list']\n\n"
        f"Feature Request:\n{refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Frontend Agent")
```

---

## Change #3: Backend Agent Prompt

**File**: `agents/backend_agent.py`

**Current** (problematic):
```python
def run_backend_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Backend Agent. Produce a short backend delivery plan.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "API/Service Changes:\n"
        "- concrete change\n"
        "- concrete change\n"
        "Data/Validation:\n"
        "- concrete validation item\n"
        "- concrete validation item\n"
        "Done Criteria: one concrete sentence\n\n"
        f"Request: {refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Backend Agent")
```

**Fixed** (replace with this):
```python
def run_backend_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a Backend Agent designing APIs and database schemas for admin features.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "API Endpoints:\n"
        "- [Specific endpoint, e.g., 'POST /api/items (create) - accepts {title, route, category}']\n"
        "- [Another endpoint, e.g., 'PUT /api/items/:id (update) - accepts {title, route, category}']\n"
        "- [Another endpoint, e.g., 'PATCH /api/items/:id/disable (soft delete) - no body required']\n"
        "Data Model: [Specific schema, e.g., 'Item {id UUID, title string 3-100 chars, route string unique, category string, disabled_at datetime}']\n"
        "Validation Rules:\n"
        "- [Specific rule, e.g., 'title is required, 3-100 characters']\n"
        "- [Another rule, e.g., 'route must be unique per category, alphanumeric + hyphens only']\n"
        "- [Another rule, e.g., 'created_by must match authenticated user ID']\n"
        "Authorization: [Specific policy, e.g., 'Only admin role can create/update/delete items, reading allowed for admins only']\n\n"
        f"Feature Request:\n{refined_story}"
    )
    return invoke_with_retry(llm, prompt, "Backend Agent")
```

---

## Change #4: QA Agent Prompt

**File**: `agents/qa_agent.py` (check current code first)

**If current uses placeholder template**, replace with:
```python
def run_qa_agent(refined_story: str, llm: BaseChatModel) -> str:
    prompt = (
        "You are a QA Agent creating test plans for admin features.\n"
        "Use concrete statements only. Return only final output with no analysis text.\n"
        "Return exactly:\n"
        "Happy Path Tests:\n"
        "- [Specific test, e.g., 'Create item with valid title and route → Item appears in table']\n"
        "- [Another test, e.g., 'Edit item → Changes reflected in table immediately']\n"
        "- [Another test, e.g., 'Disable item → Item grayed out, counter decrements']\n"
        "Error Cases:\n"
        "- [Specific error test, e.g., 'Submit empty title → Validation error shown']\n"
        "- [Another error test, e.g., 'Try duplicate route → Conflict error shown']\n"
        "Security Tests:\n"
        "- [Specific security test, e.g., 'Non-admin user tries to create item → 403 Forbidden']\n"
        "- [Another security test, e.g., 'User tries to edit another user\\'s item → Permission denied']\n"
        "Data Validation:\n"
        "- [Specific data test, e.g., 'Title with 150 characters → Truncated to 100']\n"
        "- [Another data test, e.g., 'Special characters in route → Validation error']\n\n"
        f"Feature Request:\n{refined_story}"
    )
    return invoke_with_retry(llm, prompt, "QA Agent")
```

---

## Change #5: Enhance Context in graph.py

**File**: `graph.py` → Function `_team_context()`

**Current** (lines ~152-159):
```python
def _team_context(state: WorkflowState) -> str:
    pm_output = (state.get("pm_output", "") or "")[:900]
    analyzer_output = (state.get("analyzer_output", "") or "")[:700]
    return (
        f"Original User Story:\n{state.get('user_story', '')}\n\n"
        f"PM Output:\n{pm_output}\n\n"
        f"Analyzer Output:\n{analyzer_output}"
    )
```

**Replace with**:
```python
def _team_context(state: WorkflowState) -> str:
    """Provide rich, structured context to team agents."""
    user_story = state.get("user_story", "")
    
    # Extract story components
    story_title = ""
    story_desc = ""
    story_criteria = []
    
    for line in user_story.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("title:"):
            story_title = stripped.split(":", 1)[1].strip()
        elif stripped.lower().startswith("description:"):
            story_desc = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("- "):
            story_criteria.append(stripped.lstrip("- ").strip())
    
    pm_output = (state.get("pm_output", "") or "")[:500]
    task_type = state.get("classification", "unknown").upper()
    
    criteria_text = "\n".join(f"  - {c}" for c in story_criteria if c)
    
    return (
        f"TASK CLASSIFICATION: {task_type}\n"
        f"Story Title: {story_title}\n"
        f"Story Description: {story_desc}\n\n"
        f"ACCEPTANCE CRITERIA (MUST IMPLEMENT):\n"
        f"{criteria_text}\n\n"
        f"DETAILED CONTEXT:\n"
        f"{pm_output}"
    )
```

---

## Change #6: Improve Output Extraction in graph.py

**File**: `graph.py` → Function `finalize_node()`

**Current** (lines ~205-223):
```python
def finalize_node(state: WorkflowState) -> Dict[str, str]:
    story_line = extract_user_story(state.get("pm_output", ""), state.get("user_story", ""))

    lines = [
        "STORY DELIVERY PLAN",
        "===================",
        "",
        f"Story: {story_line}",
        f"Task Type: {state.get('classification', 'unknown').upper()}",
        "",
        "Team Tasks:",
    ]

    for team in state.get("selected_teams", []):
        team_title = team.replace("_agent", "").replace("_", " ").title()
        team_text = state.get("team_outputs", {}).get(team, "")
        team_task = first_bullet(team_text)
        if is_generic_task(team_task):
            team_task = fallback_team_task(team_title, story_line)
        lines.append(f"- {team_title}: {team_task}")

    return {"final_output": "\n".join(lines).strip()}
```

**Replace with**:
```python
def _extract_team_task(team_text: str, max_length: int = 250) -> str:
    """Extract highest-quality task line from team output."""
    if not team_text or not team_text.strip():
        return None
    
    lines = team_text.splitlines()
    
    # Look for labeled lines that contain actual content
    for i, line in enumerate(lines):
        stripped = line.strip()
        
        # Skip section headers (lines with colons but no bullet)
        if ":" in stripped and not stripped.startswith("-"):
            continue
        
        # Look for bullet points with substance
        if stripped.startswith("-") or stripped.startswith("•"):
            content = stripped.lstrip("-• ").strip()
            
            # Reject if too short or contains generic words
            if (content and len(content) > 20 and 
                "concrete" not in content.lower() and
                "no action" not in content.lower()):
                return content[:max_length]
    
    # Fallback: look for first substantial non-label line
    for line in lines:
        candidate = line.strip()
        if (candidate and 
            len(candidate) > 25 and 
            ":" not in candidate and
            "concrete" not in candidate.lower() and
            not candidate.startswith("-")):
            return candidate[:max_length]
    
    return None


def finalize_node(state: WorkflowState) -> Dict[str, str]:
    """Assemble final delivery plan with quality team tasks."""
    story_line = extract_user_story(state.get("pm_output", ""), state.get("user_story", ""))

    lines = [
        "STORY DELIVERY PLAN",
        "===================",
        "",
        f"Story: {story_line}",
        f"Task Type: {state.get('classification', 'unknown').upper()}",
        "",
        "Team Tasks:",
    ]

    for team in state.get("selected_teams", []):
        team_title = team.replace("_agent", "").replace("_", " ").title()
        team_text = state.get("team_outputs", {}).get(team, "")
        
        # Try smart extraction
        team_task = _extract_team_task(team_text)
        
        # Use fallback if extraction didn't work
        if not team_task or is_generic_task(team_task):
            team_task = fallback_team_task(team_title, story_line)
        
        lines.append(f"- {team_title}: {team_task}")

    return {"final_output": "\n".join(lines).strip()}
```

---

## Summary of Changes

| File | Function | Change | Time |
|------|----------|--------|------|
| `agents/design_agent.py` | `run_design_agent()` | Replace prompt with real examples | 5 min |
| `agents/frontend_agent.py` | `run_frontend_agent()` | Replace prompt with real examples | 5 min |
| `agents/backend_agent.py` | `run_backend_agent()` | Replace prompt with real examples | 5 min |
| `agents/qa_agent.py` | `run_qa_agent()` | Replace prompt with real examples | 5 min |
| `graph.py` | `_team_context()` | Enhance with structured context | 5 min |
| `graph.py` | `finalize_node()` | Add smart extraction logic | 5 min |

**Total Implementation Time**: ~30 minutes

---

## Testing After Changes

```powershell
# Quick test to verify changes took effect
cd c:\Users\Lenovo\Downloads\SDLC_Agents

python -c "
from graph import run_workflow

story = '''Title: Admin Menu Update
Description: Admin wants to manage menu items and see active count
Acceptance Criteria:
- Admin can create menu items
- Admin can edit menu items
- Admin can deactivate menu items
- Counter shows active items count'''

result = run_workflow(story)
output = result.get('final_output', '')

# Check for success indicators
if 'concrete' in output.lower() or 'one concrete' in output:
    print('❌ FAIL: Still contains placeholder text')
else:
    print('✅ PASS: No placeholder text')

if len(output) > 400:
    print('✅ PASS: Output is substantial')
else:
    print('⚠️  CHECK: Output might be too short')

print()
print('=== OUTPUT PREVIEW ===')
print(output[:500])
"
```

---

## Next Steps

1. **Make Changes**: Copy/paste code from above into respective files
2. **Verify Syntax**: Use `python -m py_compile filename.py` to check for errors
3. **Test**: Run the test script above
4. **Run App**: `uv run streamlit run main.py`
5. **Validate**: Check that team tasks are specific and actionable

