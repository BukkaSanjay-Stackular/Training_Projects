# Diagnostic Checklist: Is Your System Working?

## Quick Health Check

Run this to see current output quality:

```powershell
cd c:\Users\Lenovo\Downloads\SDLC_Agents

# Test the system
python -c "
from graph import run_workflow

story = '''Title: Admin Menu Update
Description: Admin can manage menu items
Acceptance Criteria:
- Admin can create menu items
- Admin can edit menu items
- Admin can disable menu items
- Shows count of active items'''

result = run_workflow(story)

print('=== SYSTEM HEALTH CHECK ===')
print('Classification:', result.get('classification'))
print('Teams routed:', result.get('selected_teams'))
print()
print('=== STORY ===')
print(result.get('pm_output', 'NO OUTPUT')[:300])
print()
print('=== FINAL OUTPUT ===')
print(result.get('final_output', 'NO OUTPUT'))
"
```

---

## Diagnostic Questions

### ✅ Does Your System Currently...

- [ ] Run without crashing?
- [ ] Complete all 7 workflow steps?
- [ ] Extract a story from input?
- [ ] Classify the task type (feature/bug/enhancement)?
- [ ] Route to design/frontend/backend/qa teams?
- [ ] Return output for each team?
- [ ] Assemble a final delivery plan?

**If ALL checkboxes ✅**: Your system is **functionally working** but output quality is poor.

---

## Output Quality Assessment

### Current Output Quality (Rate Each)

#### PM Agent Output
```
User Story: [what user sees here]
Acceptance Criteria: [listed]
Assumptions: [listed]
```

- [ ] Contains original input text? (BAD - should be refined)
- [ ] Contains template placeholders? (BAD - like "one concrete sentence")
- [ ] Refined and structured? (GOOD)
- [ ] Makes business sense? (GOOD)

**DIAGNOSIS**: If extracting from input or showing templates → _needs narrative improvement_

#### Design Agent Output
```
Design Goals: [text]
UI/UX Notes: [bullets]
Risks: [text]
```

- [ ] Contains "concrete note"? (BAD)
- [ ] Contains "one concrete sentence"? (BAD)
- [ ] Mentions specific screens/components? (GOOD - like "Dashboard table", "Edit modal")
- [ ] Describes layout and interactions? (GOOD)

**DIAGNOSIS**: If showing placeholders → _prompt needs real examples_

#### Frontend Agent Output
```
UI Components: [bullets]
Client Logic: [bullets]
Done Criteria: [text]
```

- [ ] Contains "concrete component"? (BAD)
- [ ] Contains "concrete logic"? (BAD)
- [ ] Names actual components? (GOOD - like "ItemTable", "EditForm", "Counter")
- [ ] Describes state management? (GOOD)
- [ ] Specifies API integration? (GOOD)

**DIAGNOSIS**: If showing placeholders → _prompt needs real examples_

#### Backend Agent Output
```
API/Service Changes: [bullets]
Data/Validation: [bullets]
Done Criteria: [text]
```

- [ ] Contains "concrete change"? (BAD)
- [ ] Contains "concrete validation item"? (BAD)
- [ ] Lists specific API endpoints? (GOOD - like "POST /items", "PUT /items/:id")
- [ ] Defines database schema? (GOOD)
- [ ] Specifies validation rules? (GOOD)

**DIAGNOSIS**: If showing placeholders → _prompt needs real examples_

#### QA Agent Output
```
[Test scenarios listed]
```

- [ ] Is generic/vague? (BAD)
- [ ] Contains "positive test case: a valid scenario"? (BAD - this is from the template!)
- [ ] Lists specific test steps? (GOOD - like "Create item → Verify appears in table")
- [ ] Covers happy path AND errors? (GOOD)
- [ ] Includes security tests? (GOOD)

**DIAGNOSIS**: If generic or using template language → _prompt needs specific examples_

---

## Root Cause Identification Matrix

| Symptom | Diagnosis | Solution |
|---------|-----------|----------|
| "concrete X" in output | Model echoes prompt placeholders | Replace placeholders with real examples |
| Generic task descriptions | Weak prompts, weak context | Improve `_team_context()` function |
| Same output every time | Model not understanding story | Add more story details to prompt |
| First bullet is useless | Output extraction too simple | Improve `_extract_team_task()` logic |
| Fallback tasks appear often | Prompts producing low-quality output | Fix primary prompts first |
| Teams don't know what to do | Tasks are too generic/vague | Make tasks specific and actionable |

---

## System State Assessment

### Functional Status (Can It Run?)
- [ ] System runs without crashing → ✅ WORKING
- [ ] All agents execute → ✅ WORKING
- [ ] Output is produced → ✅ WORKING

**Functional Status**: ✅ **HEALTHY** - System runs correctly

### Output Quality Status (Is Output Useful?)
- [ ] Design tasks mention specific screens/components → ✅ GOOD
- [ ] Frontend tasks mention specific components/state → ✅ GOOD
- [ ] Backend tasks mention specific APIs/schema → ✅ GOOD
- [ ] QA tasks mention specific test scenarios → ✅ GOOD

Count checkmarks... If 0-2: ❌ **POOR** | If 2-4: ⚠️ **FAIR** | If 4: ✅ **GOOD**

**Output Status**: Likely ❌ **POOR TO FAIR** - Needs improvement

### Overall Assessment

```
Functionality: ✅ WORKING (runs without errors)
Output Quality: ❌ POOR (generic/template text, not actionable)
Root Cause: ⚠️ FIXABLE (bad prompts and context, not fundamental design)
Fix Effort: 🟢 LOW (45 minutes to 1 hour)
Impact: 🔴 HIGH (transforms from POC to useful tool)
```

---

## Pre-Fix vs Post-Fix Comparison

### BEFORE Fix
```
INPUT:
  Title: Admin Menu Manager
  Description: Admin can manage menu items
  
OUTPUT:
  Story: Admin can manage menu items
  
  Design: concrete note
  Frontend: concrete logic
  Backend: concrete validation item
  QA: Positive test case: a valid scenario...
  
VALUE TO TEAMS: ❌ LOW - Too generic, don't know what to build
```

### AFTER Fix
```
INPUT:
  Title: Admin Menu Manager
  Description: Admin can manage menu items
  Acceptance Criteria:
    - Create, edit, disable items
    - Show count of active items
  
OUTPUT:
  Story: Admin can manage menu items with real-time count of active items
  
  Design: Create Admin Dashboard table, Item Editor modal, Confirmation dialog
  Frontend: Build ItemTable, ItemForm, Counter components with items[] state
  Backend: Create POST /items, PUT /items/:id, PATCH /items/:id/disable endpoints
  QA: Test create item → appears in table, invalid route rejected, non-admin gets 403
  
VALUE TO TEAMS: ✅ HIGH - Specific, actionable, teams know what to build
```

---

## Priority Fix Order

### CRITICAL (Do First)
1. [ ] Replace placeholder prompts in agent files (design/frontend/backend/qa)
   - Time: 15 minutes
   - Impact: HIGH - Eliminates placeholder text in output

### HIGH (Do Second)  
2. [ ] Improve context passed to agents via `_team_context()`
   - Time: 15 minutes
   - Impact: MEDIUM - Helps agents understand story better

### HIGH (Do Third)
3. [ ] Better output extraction in `finalize_node()`
   - Time: 15 minutes
   - Impact: MEDIUM - Ensures quality content is selected

### MEDIUM (Optional)
4. [ ] Upgrade language model (if time permits)
   - Time: 10 minutes
   - Impact: MEDIUM - Better reasoning, not strictly necessary

---

## Testing Checklist

### After Implementing Fixes

- [ ] No syntax errors in modified files
- [ ] System still runs end-to-end
- [ ] Design output mentions specific screens/components
- [ ] Frontend output mentions specific components/state
- [ ] Backend output mentions specific endpoints/fields
- [ ] QA output mentions specific test scenarios
- [ ] No "concrete X" placeholder text in any output
- [ ] Tasks are actionable (teams know what to do)

---

## Success Metrics

### Goal: Transform from Placeholder → Actionable Tasks

**BEFORE**:
```
✗ Contains placeholder text
✗ Generic task descriptions
✗ Teams unclear what to build
✗ Can't distinguish between different user stories
```

**AFTER**:
```
✓ Concrete, specific language
✓ Actionable task descriptions
✓ Teams know exactly what to build
✓ Each story produces unique team tasks
```

---

## Confidence Levels

### Confidence This Fix Will Work

**How confident am I that fixing prompts will solve the problem?**
- Root cause: ⭐⭐⭐⭐⭐ (100% - definitively identified)
- Solution approach: ⭐⭐⭐⭐⭐ (100% - clear path forward)
- Implementation difficulty: ⭐⭐⭐⭐⭐ (Easy - straightforward changes)
- Result quality: ⭐⭐⭐⭐⭐ (High - will be actionable)

**Overall**: 🟢 **VERY HIGH CONFIDENCE** (95%+) that fixes will work

---

## What NOT to Change

- ❌ Don't add more fallback logic (fallbacks are masking root cause)
- ❌ Don't increase model token limits (won't help with placeholder text)
- ❌ Don't change workflow structure (it's correct)
- ❌ Don't rewrite llm_utils (retry logic is working fine)

**Focus Only On**:
- ✅ Prompt templates (remove placeholders, add real examples)
- ✅ Context passed to agents (make it richer, more structured)
- ✅ Output extraction (make it smarter about quality)

---

## Expected Outcomes

### In 1 Hour (After Fixes)

```
You'll have:
✅ Design tasks that mention actual screens and components
✅ Frontend tasks that mention actual React/Vue components
✅ Backend tasks that mention actual API endpoints
✅ QA tasks that mention actual test scenarios

Teams will be able to:
✅ Read a task and immediately understand what to build
✅ Know the acceptance criteria they must meet
✅ Know what API/UI/design they're integrating with

Your system will be:
✅ A functional SDLC orchestration tool
✅ Capable of generating actionable team deliverables
✅ Much more useful as a POC and potential product
```

---

## Final Verification

After implementing fixes, run this:

```powershell
# Test that placeholders are gone
$output = python -c "
from graph import run_workflow
result = run_workflow('Title: Test\nDescription: test feature\nAcceptance Criteria:\n- requirement 1\n- requirement 2')
print(result.get('final_output'))
"

# Check for placeholder tokens
if ($output -match 'concrete|criterion 1|component 1|change 1') {
    Write-Host "❌ FAIL: Still contains placeholder text"
} else {
    Write-Host "✅ PASS: No placeholder text detected"
}

# Check for substance
if ($output.Length -gt 300) {
    Write-Host "✅ PASS: Output is substantive"
} else {
    Write-Host "❌ FAIL: Output appears too short"
}
```

---

## Summary

| Aspect | Status | Action |
|--------|--------|--------|
| System Functionality | ✅ Works | No change needed |
| Output Quality | ❌ Poor | Fix prompts (15 min) |
| Context Richness | ⚠️ Fair | Improve context (15 min) |
| Output Selection | ⚠️ Fair | Better extraction (15 min) |
| Overall Assessment | ⚠️ FIXABLE | 45 min to production-ready |

**You are 45 minutes away from a working SDLC orchestration system!**

