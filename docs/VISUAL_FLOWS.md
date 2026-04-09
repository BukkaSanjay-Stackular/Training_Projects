# Visual Flow Diagrams

## Current Flow (❌ BROKEN: Generic Output)

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER STORY INPUT                           │
│                                                                 │
│  Title: Admin Menu Update                                       │
│  Description: Admin can manage menu items                       │
│  Criteria: Create, edit, disable items, show counter            │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ↓
        ┌────────────────────────┐
        │    PM Agent            │
        │  (Extracts story)      │
        └────────┬───────────────┘
                 │ pm_output = "User Story: ..." with criteria
                 ↓
        ┌────────────────────────┐
        │  Analyzer Agent        │
        │  (Classify task)       │
        └────────┬───────────────┘
                 │ classification = "feature", teams = [design, frontend, backend, qa]
                 ↓
        ┌────────────────────────┐
        │    Router Node         │
        │  (Select teams)        │
        └────────┬───────────────┘
                 │
    ┌────────────┼────────────┬────────────┐
    │            │            │            │
    ↓            ↓            ↓            ↓
┌────────┐  ┌─────────┐  ┌─────────┐  ┌────┐
│DESIGN  │  │FRONTEND │  │BACKEND  │  │ QA │
└───┬────┘  └────┬────┘  └────┬────┘  └──┬─┘
    │            │            │          │
    │ PROBLEM: This prompt:   │          │
    │ "Return exactly:        │          │
    │  Design Goals: one concrete sentence
    │  UI/UX Notes:           │          │
    │  - concrete note"       │          │
    │            │            │          │
    │ Model outputs EXACTLY:  │          │
    │ "Design Goals: one concrete sentence
    │  UI/UX Notes:           │          │
    │  - concrete note"       │          │
    │            │            │          │
    ↓            ↓            ↓          ↓
┌─────────────────────────────────────────────┐
│         FINALIZE: Extract First Bullet      │
│                                             │
│ Design: "concrete note" ❌ GENERIC          │
│ Frontend: "concrete logic" ❌ GENERIC       │
│ Backend: "concrete validation item" ❌      │
│ QA: "Positive test case..." ❌ GENERIC      │
└─────────────────────────────────────────────┘
        │
        ↓ (Fallback kicks in)
┌─────────────────────────────────────────────┐
│   OUTPUT (After Fallback Detection)         │
│                                             │
│ Design: Define UX flow for... [story]       │
│ Frontend: Build UI for... [story]           │
│ Backend: Implement APIs for... [story]      │
│ QA: Create tests for... [story]             │
│                                             │
│ ✅ Not generic BUT still lacks specifics    │
│ ❌ Teams don't know WHAT to build           │
└─────────────────────────────────────────────┘
```

---

## Desired Flow (✅ FIXED: Specific Output)

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER STORY INPUT                           │
│                                                                 │
│  Title: Admin Menu Update                                       │
│  Description: Admin can manage menu items                       │
│  Criteria: Create, edit, disable items, show counter            │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ↓
        ┌────────────────────────┐
        │    PM Agent            │
        │  (Extracts story)      │
        └────────┬───────────────┘
                 │ pm_output = refined story + criteria
                 ↓
        ┌────────────────────────┐
        │  Analyzer Agent        │
        │  (Classify task)       │
        └────────┬───────────────┘
                 │ classification = "feature", teams = [design, frontend, backend, qa]
                 ↓
        ┌────────────────────────┐
        │    Router Node         │
        │  (Select teams)        │
        ├────────┬────────────────┤
        │ENRICHED CONTEXT:       │
        │- Story title & desc    │
        │- Acceptance criteria   │
        │- Task type             │
        │- Structured format     │
        └────────┬────────────────┘
                 │
    ┌────────────┼────────────┬────────────┐
    │            │            │            │
    ↓            ↓            ↓            ↓
┌────────┐  ┌─────────┐  ┌─────────┐  ┌────┐
│DESIGN  │  │FRONTEND │  │BACKEND  │  │ QA │
└───┬────┘  └────┬────┘  └────┬────┘  └──┬─┘
    │            │            │          │
    │ FIXED: This prompt:     │          │
    │ "Return exactly:        │          │
    │  Design Goals: Admin can│          │
    │  manage items with...   │          │
    │  UI/UX Notes:           │          │
    │  - Data table with...   │          │
    │  - Modal form with..."  │          │
    │            │            │          │
    │ Model outputs REAL:     │          │
    │ "Design Goals: Admin can│          │
    │ manage menu items...    │          │
    │  UI/UX Notes:           │          │
    │  - Data table with      │          │
    │    columns, edit btns    │          │
    │  - Modal with form..."   │          │
    │            │            │          │
    ↓            ↓            ↓          ↓
┌──────────────────────────────────────────────────┐
│      SMART EXTRACTION: Pick Quality Content     │
│                                                  │
│ [Validate quality]                              │
│ [Skip generic phrases]                          │
│ [Select substantial content]                    │
│                                                  │
│ Design: Data table showing all items with        │
│         edit/disable buttons, Edit modal form    │
│                                                  │
│ Frontend: Build ItemTable, ItemForm, Counter    │
│           components managing items[] state      │
│                                                  │
│ Backend: Create POST /items, PUT /items/:id,    │
│          PATCH /items/:id/disable endpoints      │
│                                                  │
│ QA: Test creation flow, validation errors,      │
│     authorization checks                        │
└──────────────────────────────────────────────────┘
        │
        ↓ (No fallback needed - output is good!)
┌──────────────────────────────────────────────────┐
│         FINAL OUTPUT (Real Tasks)                │
│                                                  │
│ Story: Admin can manage menu items with live    │
│ counter of active items                         │
│                                                  │
│ Design Task:                                     │
│ - Create Admin Dashboard screen with table      │
│ - Add Item Editor modal with form fields        │
│ - Add Confirmation dialog for soft delete       │
│ - Table columns: ID, Title, Route, Status       │
│                                                  │
│ Frontend Task:                                   │
│ - Build ItemTable component (fetch, paginate)   │
│ - Build ItemForm modal (create/edit)            │
│ - Build Counter widget (shows active count)     │
│ - Manage items[], selectedItem, isLoading state │
│ - Call GET /items, POST /items, PUT /items/:id  │
│                                                  │
│ Backend Task:                                    │
│ - Create POST /api/items (create)               │
│ - Create PUT /api/items/:id (update)            │
│ - Create PATCH /api/items/:id/disable (delete)  │
│ - Database: MenuItem {id, title, route unique}  │
│ - Validation: title 3-100 chars, route unique   │
│ - Auth: admin-only access                       │
│                                                  │
│ QA Task:                                         │
│ - Test: Create item → appears in table          │
│ - Test: Edit item → changes reflected           │
│ - Test: Disable item → marked inactive          │
│ - Test: Invalid title → error shown             │
│ - Test: Duplicate route → validation error      │
│ - Test: Non-admin → 403 forbidden               │
│                                                  │
│ ✅ Specific                                      │
│ ✅ Actionable                                    │
│ ✅ Teams know what to build                      │
│ ✅ Ready for implementation                      │
└──────────────────────────────────────────────────┘
```

---

## The Problem: Prompt Echo

### How Prompt Templates Cause Echo

```
CURRENT PROMPT (agents/design_agent.py):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"You are a Design Agent.
Return exactly:
Design Goals: one concrete sentence
UI/UX Notes:
- concrete note
- concrete note
Risks: one concrete short note"

What qwen3:4b Does:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Reads prompt
2. Sees "Design Goals: one concrete sentence" example
3. Thinks THAT'S the expected output
4. Outputs EXACTLY: "Design Goals: one concrete sentence"
5. Sees "- concrete note" example
6. Outputs EXACTLY: "- concrete note"

RESULT: Placeholder Echo ❌
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FIXED PROMPT (agents/design_agent.py):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"You are a Design Agent.
Return exactly:
Design Goals: Admin can manage items with real-time counter
UI/UX Notes:
- Data table showing items with edit/disable buttons
- Modal form for creating/editing menu items
Risks: Ensure live updates don't cause performance issues"

What qwen3:4b Does:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Reads prompt
2. Sees "Design Goals: Admin can manage items..." example
3. Generates SIMILAR output about THIS story
4. Outputs: "Design Goals: Admin can create/edit/disable items with counter"
5. Sees real note example "- Data table showing items..."
6. Outputs similar: "- Data table with columns for ID, title, route, status"

RESULT: Real Output ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Context Improvement

### How Better Context Helps Agents

```
CURRENT: Agents receive raw input
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Title: Admin Menu Update
Description: As a platform admin...
Acceptance Criteria:
- Admin can create, edit, disable menu items
- System shows live items left counter
- Validation blocks empty title and duplicate route

Agent thinks: "What's important? Everything?"
Result: Generic output, doesn't know what's critical ❌

IMPROVED: Agents receive structured context
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BUSINESS CONTEXT:
Task Type: FEATURE
Story: Admin Menu Manager
Description: Admin users need to manage system menu items

ACCEPTANCE CRITERIA (MUST implement):
- Create new menu items
- Edit existing menu items
- Disable menu items (soft delete)
- Display counter of active items
- Validate non-empty title
- Enforce unique routes

DESIGN CONSTRAINTS:
- Mobile responsive
- Atomic operations only
- Real-time counter updates

Agent thinks: "Clear priorities, know what to focus on"
Result: Specific output targeting requirements ✅
```

---

## Output Extraction Comparison

### Current (Too Simple)

```
Agent outputs:
Design Goals: one concrete sentence
UI/UX Notes:
- concrete note
- concrete note
Risks: one concrete short note

first_bullet() function:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
for line in text.splitlines():
    if line.startswith("-"):
        return line.lstrip("- ")  ← Just grabs first bullet!

Takes: "- concrete note"
Returns: "concrete note" ❌ Garbage
```

### Improved (Smarter)

```
Agent outputs:
Design Goals: Admin can manage menu items with counter
UI/UX Notes:
- Data table with columns: ID, Title, Route, Status
- Add Item button opens modal with form
Risks: Ensure table doesn't slow with large datasets

_extract_team_task() function:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Look for labeled sections (lines with ":")
2. Find first substantial bullet (len > 15 chars)
3. Skip generic/placeholder content ("concrete", "no task")
4. Return first quality line found
5. Fallback: First substantial non-label line

Takes: "- Data table with columns: ID, Title, Route, Status"
Returns: "Data table with columns..." ✅ Real content
```

---

## Fix Effort vs Impact

```
                  IMPACT
                    ↑
                    │
            HIGH    │  ✅ Fix Prompts (15 min)
            │       │  ✅ Improve Context (15 min)
            │       │  ✅ Better Extraction (15 min)
            │       │
            │       │
            └───────┴──────────────────→
                    LOW            HIGH
                    EFFORT

❌ Add more fallback logic - High effort, low impact
✅ Fix root cause (prompts) - Low effort, high impact
```

---

## Success Indicators

```
BEFORE Fix                          AFTER Fix
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Output Quality:                     Output Quality:
├─ Placeholder text ❌             ├─ Real examples ✅
├─ Generic descriptions ❌         ├─ Specific tasks ✅
├─ Teams confused ❌              ├─ Teams understand ✅
└─ Can't execute ❌                └─ Can start work ✅

Task Clarity:                       Task Clarity:
├─ "Define UX flow" ❌            ├─ "Create 3 screens,
├─ "Build UI" ❌                  │   name them, list
├─ "APIs needed" ❌               │   components..." ✅
└─ "Create tests" ❌              └─ "Specific test
                                     scenarios..." ✅

Team Readiness:                     Team Readiness:
├─ Need to ask for details ❌     ├─ Have all details ✅
├─ Need to infer design ❌        ├─ Know design ✅
├─ Need to guess APIs ❌          ├─ Know APIs ✅
└─ Don't know what tests ❌       └─ Know test scope ✅

Value to Teams: ⭐ (1 star)        Value to Teams: ⭐⭐⭐⭐⭐ (5 stars)
```

---

## Implementation Roadmap

```
┌─────────────────────────────────────────────────────────┐
│           START: Current System Running                 │
│         (45 min to implementation complete)             │
└───────────────────┬─────────────────────────────────────┘
                    │
         ┌──────────┴──────────┐
         │ READ START_HERE.md  │
         │ (5 minutes)         │
         └──────────┬──────────┘
                    │
         ┌──────────┴────────────────────┐
         │ FIX #1: Update Prompts        │
         │ (agents/*.py files)           │
         │ (15 minutes)                  │
         └──────────┬────────────────────┘
                    │
         ┌──────────┴────────────────────┐
         │ FIX #2: Improve Context       │
         │ (graph.py _team_context)      │
         │ (15 minutes)                  │
         └──────────┬────────────────────┘
                    │
         ┌──────────┴────────────────────┐
         │ FIX #3: Better Extraction     │
         │ (graph.py finalize_node)      │
         │ (15 minutes)                  │
         └──────────┬────────────────────┘
                    │
         ┌──────────┴────────────────────┐
         │ TEST: Run Streamlit App       │
         │ (5 minutes)                   │
         └──────────┬────────────────────┘
                    │
         ┌──────────┴────────────────────┐
         │ VALIDATE: Check Output        │
         │ Teams understand tasks ✅      │
         │ Tasks are specific ✅          │
         │ No placeholders ✅             │
         └──────────┬────────────────────┘
                    │
         ┌──────────┴────────────────────┐
         │   DONE: System Ready!         │
         │  (Ready for teams to use)     │
         └────────────────────────────────┘
```

