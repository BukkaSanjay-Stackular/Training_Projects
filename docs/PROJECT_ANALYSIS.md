# SDLC Agent Orchestration - Root Cause Analysis

## Executive Summary
**Status**: System runs but produces **generic/template output instead of actionable team tasks**  
**Root Cause**: Small model (qwen3:4b) echoes placeholder text from prompts instead of generating real content  
**Impact**: Teams receive vague task descriptions like "concrete logic", "validation item" rather than meaningful work  

---

## Current Workflow Architecture

```
User Story Input
    ↓
[PM Agent] → Extracts story + acceptance criteria
    ↓
[Analyzer Agent] → Classifies task type (feature/bug/enhancement)
    ↓
[Router] → Selects teams (Design, Frontend, Backend, QA)
    ↓
[4 Team Agents in Parallel] → Generate team-specific deliverables
    ↓
[Finalize] → Assembles story + team tasks
    ↓
Output: STORY DELIVERY PLAN with Team Tasks
```

---

## The Core Problem: Prompt Template Echo

### What's Happening Now

When you submit a user story:
```
Title: Admin Menu Update with Remaining Items Counter
Description: As a platform admin, I want to update menu items...
Acceptance Criteria:
- Admin can create, edit, and disable menu items
- System shows live items left counter
```

The **Design Agent** receives this prompt:
```
"You are a Design Agent. Propose a concise design plan...
Return exactly:
Design Goals: one concrete sentence
UI/UX Notes:
- concrete note
- concrete note
Risks: one concrete short note"
```

The **qwen3:4b model** (small, local) does this:
1. Reads the prompt template
2. Sees examples with placeholder text ("one concrete sentence", "concrete note")
3. **Echoes back the placeholder text verbatim** instead of filling it with real content

### Real Output You're Getting
```
Design Goals: one concrete sentence
UI/UX Notes:
- concrete note
- concrete note
Risks: one concrete short note
```

### What Should Happen
```
Design Goals: Admin can manage menu items with real-time visibility of items needing review
UI/UX Notes:
- Create table view with create/edit/disable buttons for each menu item
- Add counter badge showing remaining items to review
Risks: Ensure live counter updates don't slow down page performance
```

---

## Why Current Fallback System Isn't Enough

The code has "safety net" functions:
- `is_generic_task()` → Detects generic text
- `fallback_team_task()` → Replaces with story-specific instruction

But this just **masks the problem**, not fixes it:
```python
"Define UX flow and validation/error states for: Admin Menu Update..."
```

This tells teams **WHAT TO DO (generically)** but not **HOW to do it**. Teams still need:
- Specific screens/components to build
- Specific data structures required  
- Specific API endpoints needed
- Specific test scenarios to cover

---

## Critical Issues to Fix

### Issue #1: Prompt Templates Use Placeholder Text as Examples
**File**: [agents/design_agent.py](agents/design_agent.py), [agents/frontend_agent.py](agents/frontend_agent.py), [agents/backend_agent.py](agents/backend_agent.py)

Current:
```python
prompt = (
    "Return exactly:
    Design Goals: one concrete sentence
    UI/UX Notes:
    - concrete note"
)
```

Problem: Small model copies the placeholder text literally.

### Issue #2: Model Context is Incomplete
**File**: [graph.py](graph.py#L152) - `_team_context()` function

What teams currently receive:
- Original User Story (raw input)
- PM Output (structured but generic)
- Analyzer Output (classification)

What teams **should receive**:
- **The user story**: What business value are we delivering?
- **Acceptance criteria**: What must work?
- **Design constraints**: Mobile? Accessibility? Performance?
- **Team-specific context**: What systems do they interact with?

### Issue #3: Output Extraction is Too Greedy
**File**: [graph.py](graph.py#L29) - `first_bullet()` function

Takes the FIRST bullet point from agent output, but:
- First bullet might be just a header ("Design Goals:")
- First bullet might be generic filler
- Doesn't validate if it's quality content

### Issue #4: Small Model Limitation
**Current**: qwen3:4b (70M parameter model)
- Not enough capacity to understand complex business logic
- Tends to echo templates rather than reason
- Exhausts token limit with verbose output

---

## What Each Team Agent SHOULD Output

### DESIGN AGENT
**Should Output:**
- Specific screens needed (Admin Panel, Item Edit Form, Counter Widget)
- Component hierarchy and interactions
- UX flows (happy path + error cases)
- Design decisions (colors, fonts, responsive behavior)

**Currently Outputs:**
- "concrete note" (echoed placeholder)
- Generic safety net: "Define UX flow and validation/error states for: Admin Menu..."

---

### FRONTEND AGENT  
**Should Output:**
- React/Vue/Angular components to build
- State management needed (Redux, Vuex, etc.)
- API data shapes to expect
- UI interactions and event handlers
- Client-side validation rules

**Currently Outputs:**
- "concrete logic" (template echo)
- Generic safety net: "Build UI interactions and counter update logic for: Admin Menu..."

---

### BACKEND AGENT
**Should Output:**
- API endpoints to create/modify (/api/menu/create, /api/menu/123/update, etc.)
- Data models (MenuItem schema with id, name, route, disabled_at, created_at)
- Database migrations needed
- Validation rules (non-empty title, unique route)
- Authorization checks (admin-only access)  
- Caching strategy if needed

**Currently Outputs:**
- "concrete validation item" (template placeholder)
- Generic safety net: "Implement APIs, data validation, and role checks for: Admin Menu..."

---

### QA AGENT
**Should Output:**
- Test scenarios covering acceptance criteria
- Positive tests (happy path flows)
- Negative tests (validation failures, edge cases)
- Security tests (unauthorized access attempts)
- Performance tests (if large datasets)
- Smoke test suite

**Currently Outputs:**
- "Positive test case: a valid scenario..." (generic)
- Generic safety net: "Prepare positive, negative, and edge tests for: Admin Menu..."

---

## Solution Roadmap

### Short Term (Immediate Fix - 30 min)
**Rewrite prompts to provide REAL EXAMPLES instead of placeholder text**

Example for Design Agent:
```python
prompt = f"""
You are a Design Agent creating screen designs for admin interfaces.

Story Context: {refined_story}

OUTPUT MUST HAVE:
1. Screen Names: List specific screens needed (e.g., "Admin Menu Dashboard", "Edit Menu Item Form")
2. Key Components: Specific UI components (e.g., "Table with action buttons", "Modal form for editing")
3. User Flows: Step-by-step user interactions (e.g., "Admin clicks Edit → Modal opens → Save → Table updates")
4. Design Notes: Specific design considerations (e.g., "Show confirmation before disabling items")

EXAMPLE OUTPUT:
Screen Names: Admin Menu Dashboard, Item Editor Modal
Key Components: Data table with 5 columns, floating action button, confirmation dialog
User Flows: Admin clicks Edit → Modal populates with item data → Admin modifies → Clicks Save → Table refreshes
Design Notes: Use red/warning icon for disabled items, add loading spinner during save

Generate YOUR output:
"""
```

### Medium Term (Better Solution - 2-4 hours)
**Restructure how context flows to team agents**

1. Enrich `_team_context()` with more intelligent story breakdown
2. Create "story analysis cache" to avoid re-parsing at each team
3. Provide team-specific prompts that reference story details, not templates

### Long Term (Robust Solution - 1-2 days)
**Upgrade to better language model**

Current: `qwen3:4b` (70M params)  
Options:
- `mistral:latest` (7B params) - Better reasoning
- `neural-chat` - Optimized for structured tasks
- `orca-mini:latest` - Good balance of size/quality
- Or use OpenAI/Claude API if budget allows

---

## How to Share Clear Requirements with Teams

### What Each Team Needs in Their Task Description

**INSTEAD OF**: "Define UX flow and validation/error states for: Admin Menu Update..."

**USE THIS STRUCTURE**:
```markdown
## Design Team Task
**Objective**: Create UI design for admin menu management feature

**Business Context**: Platform admins need to manage menu items and see real-time count of items pending review

**Acceptance Criteria** (must implement):
- Admin can view list of all menu items
- Admin can create new menu item (requires title and route)
- Admin can edit existing menu item
- Admin can disable menu item (soft delete)
- System shows live count of active menu items
- Validation prevents empty titles and duplicate routes

**Design Deliverables**:
1. Create three screen mockups: List View, Create Form, Edit Form
2. Define error messages for validation failures
3. Map user actions to state changes
4. Specify responsive behavior for mobile

**Success Criteria**:
- Designs show all acceptance criteria covered
- Each screen shows happy path + error state
- Layout works on desktop and mobile
```

Instead of relying on agents to infer, **give them a structured task card** with:
1. Clear objective
2. Business context
3. Acceptance criteria (hard requirements)
4. Specific deliverables (what to create, not vague goals)
5. Success metrics (how to measure completion)

---

## Files Needing Changes

1. **[agents/design_agent.py](agents/design_agent.py)** → Replace placeholder prompts with specific examples
2. **[agents/frontend_agent.py](agents/frontend_agent.py)** → Add real component names and state examples  
3. **[agents/backend_agent.py](agents/backend_agent.py)** → Specify API naming patterns and data schemas
4. **[agents/qa_agent.py](agents/qa_agent.py)** → Provide test case templates
5. **[graph.py](graph.py)** → Enhance `_team_context()` and `first_bullet()` logic
6. **[agents/pm_agent.py](agents/pm_agent.py)** → Improve story extraction to be more specific

---

## Testing the Fix

After implementing changes, test with this story:
```
Title: User Profile Page Update
Description: Add a user profile page showing avatar, bio, and follow button
Acceptance Criteria:
- Display user avatar, username, and bio
- Show follow/unfollow button
- Profile is read-only for visitors, editable for own profile
- Avatar is square and 200x200px
- Load time under 500ms
```

**Expected real output** (not placeholder):
```
Story: Add a user profile page allowing users to view and manage their public profile with follow functionality

Team Tasks:

Design: 
- Create two screens: Public Profile View (read-only) and Own Profile Edit page
- Design avatar upload flow with preview
- Specify follow button placement and states (following/follow/unfollow)

Frontend:
- Build Profile component (fetch user data)
- Build AvatarUpload component with preview
- Implement FollowButton component with loading/disabled states
- Use conditional rendering for edit mode vs view mode

Backend:
- Create GET /api/users/{id}/profile endpoint
- Create POST /api/users/{id}/follow endpoint  
- Create PUT /api/users/profile endpoint (for own profile)
- Add avatar_url field to User model
- Validate avatar upload (max 2MB, image only)
- Enforce authorization (read all, edit only own)

QA:
- Test: Load public profile → avatar displays, follow button visible
- Test: Follow/unfollow toggling → request succeeds, button updates
- Test: Edit own profile → changes saved and reflected immediately
- Test: Unauthorized user tries to edit someone else's profile → gets 403 error
- Test: Upload invalid file → error message displayed
```

---

## Implementation Priority

1. **CRITICAL**: Fix prompt templates to use real examples (agents/design_agent.py, etc.)
2. **HIGH**: Improve `_team_context()` to extract and explain story details
3. **HIGH**: Better output extraction in `first_bullet()` and team task assembly
4. **MEDIUM**: Upgrade language model to improve reasoning  
5. **MEDIUM**: Create task card templates for teams to receive structured input

