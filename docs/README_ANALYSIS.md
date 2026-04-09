# PROJECT ANALYSIS SUMMARY

## Your Problem, Explained Simply

You have 4 AI agents (Design, Frontend, Backend, QA) that are supposed to take a user story and generate **specific, actionable tasks for each team**.

❌ **Currently Happening**: Agents return placeholder text like "concrete note", "validation item", etc.
✅ **Should Happen**: Agents return specific tasks like "Create AdminDashboard table component" or "Build POST /api/items endpoint"

---

## Why This Happens

Your prompts show the model EXAMPLES with placeholder text:
```python
"Return exactly:
Design Goals: one concrete sentence
UI/UX Notes:
- concrete note
- concrete note"
```

The small language model (qwen3:4b) **copies these placeholders verbatim** instead of generating real content. It's like asking "Give me a concrete example" and the model thinks the answer IS "concrete example".

---

## The Three Underlying Problems

### Problem 1: Templates Over Real Examples
Your agent prompts use placeholder text as examples. The model copies placeholders instead of creating real content.

**Fix**: Give real examples:
```python
"Return exactly:
Design Goals: Admin can manage menu items with live item counter
UI/UX Notes:
- Data table showing all menu items with edit/delete buttons
- Add Item button opens modal with title and route fields"
```

### Problem 2: Generic Context
Team agents receive raw story input without structured breakdown. They have to guess what's important.

**Fix**: Extract story details and present them clearly:
```
BUSINESS CONTEXT:
Task Type: FEATURE
Story: Admin Menu Manager
Requirements:
- Create menu items
- Edit menu items
- Disable menu items
- Show count of active items

ACCEPTANCE CRITERIA:
- Title is required (3-100 chars)
- Route must be unique
- Admins only
```

### Problem 3: Poor Output Extraction
The code grabs the first bullet line from agent output, which might be a header or generic filler.

**Fix**: Smart extraction that validates content quality before using it.

---

## Quick Reference: What Each Team Should Output

| Team | Should Output | Currently Getting | Problem |
|------|--------------|-------------------|---------|
| **DESIGN** | Specific screens (Admin Dashboard, Item Modal), components (Table, Form), user flows | "one concrete sentence", "concrete note" | Model copies template |
| **FRONTEND** | Components to build (ItemTable.tsx, ItemForm.tsx), state needed (items[], isLoading), API endpoints | "concrete component", "concrete logic" | Model copies template |
| **BACKEND** | Specific API endpoints (POST /items, PUT /items/:id), database schema, validation rules | "concrete change", "concrete validation item" | Model copies template |
| **QA** | Specific test scenarios (Create item → Should appear in table), error cases, security tests | Generic placeholder | Generic prompt template |

---

## Implementation Path (Fastest Solution)

### Step 1: Fix the Prompts (15 minutes)
Edit these files to use REAL EXAMPLES instead of placeholders:
- `agents/design_agent.py` → Replace "concrete note" with real design examples
- `agents/frontend_agent.py` → Replace "concrete component" with real component names  
- `agents/backend_agent.py` → Replace "concrete change" with real API examples
- `agents/qa_agent.py` → Replace generic test template with specific scenarios

### Step 2: Improve Agent Context (15 minutes)
Edit `graph.py` - `_team_context()` function to pass structured story breakdown instead of raw input.

### Step 3: Better Output Extraction (15 minutes)
Edit `graph.py` - improve `_extract_team_task()` to validate and extract quality content intelligently.

### Step 4: Test and Validate (20 minutes)
Run workflow with sample story, verify team tasks are specific and actionable.

**Total Time**: ~45 minutes to 1 hour
**Result**: Real, actionable team tasks instead of generic placeholders

---

## Documentation Created For You

I've created 3 detailed guides in your project:

1. **[PROJECT_ANALYSIS.md](PROJECT_ANALYSIS.md)** (3,000+ words)
   - Deep technical analysis of the problem
   - Root causes explained with code examples
   - Solutions for short/medium/long term
   - How to structure real team task cards

2. **[ACTION_PLAN.md](ACTION_PLAN.md)** (2,000+ words)
   - Step-by-step implementation guide
   - Code snippets for each fix
   - How to test each change
   - Success metrics and examples

3. **[TEAM_RESPONSIBILITIES.md](TEAM_RESPONSIBILITIES.md)** (3,000+ words)
   - What DESIGN team should output (with examples)
   - What FRONTEND team should output (with examples)
   - What BACKEND team should output (with examples)
   - What QA team should output (with examples)
   - How they all connect together

---

## Quick Example: Before and After

### Input User Story
```
Title: Admin Menu Update
Description: Admin can manage menu items with live counter
Acceptance Criteria:
- Create, edit, disable menu items
- Show count of active items
- Validation prevents empty titles
```

### BEFORE (Current - Generic)
```
Design Task: Define UX flow...
Frontend Task: Implement UI flow...
Backend Task: Implement APIs...
QA Task: Create tests...
```

### AFTER (Should Be - Specific)
```
Design Task: 
- Create 3 screens: Admin Dashboard (table), Item Editor (modal), Confirmation dialog
- Use data table component with columns: title, route, status, actions
- Edit/Disable buttons trigger modals

Frontend Task:
- Build AdminDashboard, ItemFormModal, ItemTable components
- Manage items[], selectedItem, isLoading state
- Call GET /items, POST /items, PUT /items/:id APIs
- Validate title (3-100 chars) and route (unique) on client

Backend Task:
- Create GET /api/items, POST /api/items, PUT /api/items/:id, PATCH /api/items/:id/disable
- Database schema: MenuItem {id, title, route unique, disabled_at, created_at}
- Validation: title 3-100 chars, route alphanumeric + hyphens
- Auth: admin-only access

QA Task:
- Test: Admin creates item → appears in table
- Test: Validation rejects empty title, duplicate route
- Test: Disable item marks as inactive, counter updates
- Test: Non-admin gets 403 error
```

---

## Next Steps for You

### Immediate (Do This Now)
1. Read the 3 documentation files created above
2. Understand the root cause (prompt placeholders)
3. See what good output should look like

### Short Term (Do This Next)
1. Implement the 3 fixes from ACTION_PLAN.md
2. Update agent prompts with real examples
3. Test with a sample user story
4. Validate output quality

### Medium Term (If Needed)
1. Consider upgrading language model (mistral:latest instead of qwen3:4b)
2. Create dedicated task card templates for each team
3. Add specialized prompt variations per team

### Long Term (Production)
1. Build team-specific delivery artifacts
2. Integrate with actual project management tools
3. Add approval workflows before team work begins

---

## Files to Modify (In Priority Order)

1. **agents/design_agent.py** - Replace placeholder examples
2. **agents/frontend_agent.py** - Replace placeholder examples
3. **agents/backend_agent.py** - Replace placeholder examples
4. **agents/qa_agent.py** - Replace placeholder examples
5. **graph.py** - Enhance `_team_context()` and output extraction
6. **agents/pm_agent.py** - Optional: Improve story extraction

---

## Key Insight

The system isn't broken, it's just configured wrong. The agents aren't:
- Too dumb ✅ (they work fine with better prompts)
- Too slow ✅ (they complete in reasonable time)
- Missing APIs ✅ (all integration is there)

They're just:
- **Receiving bad prompt templates** ← FIX THIS
- **Getting incomplete context** ← FIX THIS
- **Using naive output extraction** ← FIX THIS

Fix these 3 things and your system will generate real, actionable team tasks.

---

## Support Documentation

**Need more details?** See:
- How prompts work: PROJECT_ANALYSIS.md → "The Problem" section
- Implementation steps: ACTION_PLAN.md → "Quick Fixes #1-3"
- Team task examples: TEAM_RESPONSIBILITIES.md → specific examples for each team
- Testing approach: ACTION_PLAN.md → "Testing Your Fixes"

---

## Questions This Analysis Answers

**Q: Why am I getting "concrete logic" in team tasks?**
A: Your prompt says "Return one concrete logic item" - the model copies "concrete logic" literally.

**Q: The fallback tasks are generic, why?**
A: Fallbacks are meant as safety nets, not primary output. You need to fix the prompts so fallbacks aren't needed.

**Q: Should I upgrade the model?**
A: Not yet. First fix the prompts and context. qwen3:4b works fine with better instructions.

**Q: How do teams know what to do with these tasks?**
A: They don't! The tasks are too generic. Once fixed, each task will be specific and actionable.

**Q: Can I make this production-ready?**
A: Yes, after fixes. Then add approval workflow, team notification system, progress tracking.

