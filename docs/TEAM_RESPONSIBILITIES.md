# Team Responsibilities: What Each Agent Should Output

## Overview
When your agents are configured correctly, here's exactly what each team should be doing with a user story.

---

## Example User Story (Reference)
```
Title: Admin Menu Update with Remaining Items Counter
Description: As a platform admin, I want to update menu items and see how many items are left to review
Acceptance Criteria:
- Admin can create new menu items with title and route
- Admin can edit existing menu item details
- Admin can disable menu items (soft delete)
- System displays live counter of remaining active items
- Validation prevents empty titles and duplicate routes
```

---

## DESIGN TEAM: Create the Visual Blueprint

### Responsibility
Define **what screens, components, and layouts** users will see. The "UI/UX blueprint" for the feature.

### What They Receive
- **User Story**: What feature to build
- **Acceptance Criteria**: Hard requirements they must visually support
- **Context**: Task type, related systems

### What They Should Deliver
1. **Screen List**: Names of all screens/pages needed
2. **Component Breakdown**: What UI components go on each screen  
3. **User Flow**: Step-by-step interactions (Admin clicks X → Y happens → Z appears)
4. **Design Decisions**: Colors, fonts, spacing, responsive behavior, error states
5. **Constraints**: Accessibility needs, mobile requirements, performance targets

### Example Output (NOT placeholder)
```
Screens: Admin Menu Dashboard, Add Menu Item Modal, Edit Menu Item Modal, Confirmation Dialog

Components:
- Page Header with breadcrumb
- Data Table (columns: ID, Title, Route, Status, Actions) with sorting and pagination  
- Action Buttons: Add New (primary), Edit (secondary per row), Disable (danger per row)
- Add/Edit Modal: Form with Title input, Route input, Category dropdown, Save/Cancel buttons
- Confirmation Dialog: "Are you sure?" with warning for disable action
- Counter Badge: Shows "X items active, Y items disabled" in header

User Flow:
1. Admin opens Admin Menu Dashboard → See table of all menu items
2. Click "Add New" → Modal appears with empty form
3. Enter title and route → Click Save → Modal closes, table refreshes, new item appears
4. Click Edit on a row → Modal opens with item data pre-filled  
5. Modify and Save → Modal closes, table reflects changes
6. Click Disable → Confirmation dialog appears → Click Confirm → Item marked inactive, counter updates

Design Notes:
- Disable button is red/warning color to emphasize destructive action
- Show loading spinner while saving to prevent double-clicks
- Counter updates in real-time as items are added/removed
- Table is full-width on desktop, scrollable on mobile
- Modal closes automatically on successful save, shows error message if failed
- Disabled items show gray-out styling but remain visible (soft delete)
```

### Why This Matters
**Without this**: Frontend and Backend teams have to guess what the UI should look like  
**With this**: Frontend knows exactly what components to build, Backend knows what fields/endpoints to provide

---

## FRONTEND TEAM: Build the Interactive UI

### Responsibility
Implement **the screens, components, and interactions** defined by Design. Users interact with your code.

### What They Receive
- **Story + Acceptance Criteria**: What features to implement
- **Design Specifications**: Screens and components from Design team
- **PM Output**: Story and requirements summary
- **Context**: What data/APIs they'll need

### What They Should Deliver
1. **Components to Build**: List of React/Vue/etc components needed
2. **State Management**: What data needs to be stored (current items, selected item, loading states)
3. **API Integration Points**: Which Backend endpoints they'll call
4. **User Interactions**: Event handlers and state changes (click handlers, form submissions)
5. **Validation**: Client-side validation rules before sending to Backend
6. **Error Handling**: How to show and recover from errors

### Example Output (NOT placeholder)
```
Components to Build:
- AdminMenuPage (parent container, manages page state)
- MenuItemsTable (displays list, handles row clicks, shows loading/empty states)
- AddEditItemModal (form component for create/update)
- ItemActionButtons (Edit/Disable buttons with loading states)
- CounterWidget (shows active/disabled item counts)
- ConfirmationDialog (Yes/No dialog for destructive actions)

State to Manage:
- items: MenuItem[] (all menu items from API)
- selectedItem: MenuItem | null (item being edited)
- isLoading: boolean (API call in progress)
- showAddModal: boolean (show add form)
- showConfirmDialog: boolean (show delete confirmation)
- error: string | null (error message to display)
- validationErrors: {[field]: string} (form field errors)

API Integration:
- GET /api/menu/items → Load all items (called on page load)
- POST /api/menu/items → Create new item (called from Add modal)
- PUT /api/menu/items/:id → Update item (called from Edit modal)
- PATCH /api/menu/items/:id/disable → Soft delete item (called on confirm disable)

User Interactions:
- Click "Add New" → Open AddEditItemModal with empty fields, show POST form
- Submit form → Validate locally, POST to /api/menu/items, refresh items list
- Click Edit row → Open AddEditItemModal with item data, show PUT form
- Submit form → Validate locally, PUT to /api/menu/items/:id, refresh items list
- Click Disable → Show ConfirmationDialog, PATCH on confirm, refresh list, update counter

Validation:
- Title: required, 3-100 characters
- Route: required, unique (check against items in state), alphanumeric + hyphens only
- Show validation errors inline below form fields
- Disable Submit button if form invalid

Error Handling:
- Network error? Show toast "Failed to save, please try again"
- Validation error from server? Show message in modal
- Item no longer exists? Dismiss modal, refresh list
- Unauthorized? Show toast "You don't have permission for this"
```

### Why This Matters
**Without this**: Frontend builds unknown components, API integration is guesswork, UX is broken  
**With this**: Frontend knows exactly what to code, how to handle state, what APIs exist, what errors to catch

---

## BACKEND TEAM: Build the APIs and Data Layer

### Responsibility
Implement **the APIs, database, validation, and business logic** that stores and manages data. The "engine" that powers everything.

### What They Receive
- **Story + Acceptance Criteria**: What features to build
- **Design Blueprint**: What screens/modals exist so they know what API endpoints are needed
- **Frontend Spec**: What endpoints and data shapes Frontend expects
- **Context**: Task type, authorization requirements

### What They Should Deliver
1. **API Endpoints**: List of routes (POST, GET, PUT, PATCH, DELETE)
2. **Data Models**: Database schema and field definitions
3. **Validation Rules**: What makes data valid or invalid
4. **Authorization**: Who is allowed to do what
5. **Business Logic**: Complex flows, calculations, constraints
6. **Error Responses**: What error messages to return and when

### Example Output (NOT placeholder)
```
API Endpoints:

POST /api/menu/items
- Creates new menu item
- Body: { title: string, route: string, category?: string }
- Response: { id, title, route, category, disabled_at: null, created_at }
- Authorization: Admin role required
- Validation: title 3-100 chars, route unique per category, alphanumeric + hyphens
- Errors: 400 if validation fails, 401 if not admin, 409 if route exists

GET /api/menu/items
- Fetches all menu items with optional filtering
- Query: ?category=sales&activeOnly=true&limit=50&offset=0
- Response: { items: MenuItem[], total: number }
- Authorization: Admin role required
- Filtering: activeOnly=true hides disabled items

PUT /api/menu/items/:id
- Updates existing menu item
- Body: { title: string, route: string, category?: string }
- Response: { id, title, route, updated_at }
- Authorization: Admin role required
- Validation: title 3-100 chars, route unique (excluding current item)
- Errors: 400 if invalid, 404 if item not found, 409 if route taken

PATCH /api/menu/items/:id/disable
- Soft-deletes the item (marks as disabled, doesn't delete from DB)
- Body: {} (empty)
- Response: { id, disabled_at: "2024-01-20T10:30:00Z" }
- Authorization: Admin role required
- Logic: Sets disabled_at timestamp, hides from active lists

Database Schema:

table menu_items (
  id: UUID primary key,
  title: string (required, 3-100 chars),
  route: string (required, alphanumeric + hyphens),
  category: string (optional),
  order: integer (for sorting),
  disabled_at: datetime (null = active, set = disabled),
  created_by: UUID (foreign key to users),
  created_at: datetime,
  updated_at: datetime,
  unique constraint (route, category) -- same route ok in different category
)

Validation Rules:
- title: non-empty, 3-100 characters, trim whitespace
- route: non-empty, alphanumeric + hyphens only, must be unique within category
- category: optional, soft default to "main" if not provided
- created_by: required, must be current user's ID
- order: auto-increment, can be re-ordered

Authorization:
- POST /items: Only admin role
- GET /items: Only admin role (can see disabled items)
- PUT /items/:id: Only admin role AND created_by = current user OR is super-admin
- PATCH /items/:id/disable: Only admin role

Business Logic:
- When item is disabled, remove from any active navigation menus
- When new item created, assign next order number automatically
- If route is changed, update any references in menu placements
- Cannot delete items completely (data preservation), only soft-delete
- Batch operations: Support bulk enable/disable?

Error Responses:
- 400 Bad Request: Title empty, route invalid, duplicate route
  Body: { error: "Validation failed", details: { route: "Route already exists in category" } }
- 401 Unauthorized: No authentication token
  Body: { error: "Not authenticated" }
- 403 Forbidden: User not admin role
  Body: { error: "Requires admin role" }
- 404 Not Found: Item ID doesn't exist
  Body: { error: "Menu item not found" }
- 409 Conflict: Route already exists
  Body: { error: "Route already exists", field: "route" }
```

### Why This Matters
**Without this**: Backend guesses API endpoints, Frontend has no contract, validation is inconsistent  
**With this**: Everyone knows the exact API contract, Frontend can call with confidence, data is consistent and valid

---

## QA TEAM: Define Test Coverage

### Responsibility
Ensure **the feature works correctly, handles edge cases, and stays secure**. The "guardian" of quality.

### What They Receive
- **Story + Acceptance Criteria**: What must work
- **Design Blueprint**: What screens to test
- **Frontend Spec**: What user flows to test
- **Backend Spec**: What APIs to test, validation rules to verify
- **Context**: Security concerns, performance targets

### What They Should Deliver
1. **Happy Path Tests**: Basic flows that should work
2. **Error/Edge Case Tests**: Invalid inputs, boundary conditions
3. **Security Tests**: Authorization, permissions, injection attacks
4. **Data Validation Tests**: Rules are enforced correctly
5. **Integration Tests**: Components work together
6. **Performance Tests**: If needed (counts, load times)

### Example Output (NOT placeholder)
```
HAPPY PATH TESTS (Feature works as designed):

Test Case 1: Create New Menu Item
- Steps:
  1. Login as admin
  2. Navigate to Admin Menu page
  3. Click "Add New" button
  4. Enter Title: "Sales Dashboard"
  5. Enter Route: "sales-dashboard"
  6. Click Save
- Expected: Item appears in table at top, counter increments, modal closes
- Data Check: DB shows new record with non-null created_at, disabled_at = null

Test Case 2: Edit Existing Menu Item
- Steps:
  1. In table, click Edit on "Sales Dashboard" row
  2. Change Title to "Sales Analytics"
  3. Click Save
- Expected: Table updates immediately, modal closes, updated_at changes in DB
- Data Check: Route unchanged, updated_at > created_at

Test Case 3: Disable Menu Item
- Steps:
  1. Click Disable on "Sales Analytics" row
  2. Confirmation dialog appears
  3. Click Confirm
- Expected: Item shown in grayed-out styling, counter decrements, disabled_at is set
- Data Check: disabled_at is not null, item still in DB

Test Case 4: Filter Active Items Only
- Steps:
  1. Load page with both active and disabled items
  2. Click "Show Active Only" filter
- Expected: Only active items display, total count updates in counter
- Data Check: Disabled items are hidden from view

NEGATIVE TESTS (Error handling):

Test Case 5: Validation - Empty Title
- Steps:
  1. Click Add New
  2. Leave Title blank
  3. Enter Route: "test-route"
  4. Click Save
- Expected: Error message "Title is required" appears below Title field
- Data Check: No DB insert occurs

Test Case 6: Validation - Invalid Route Characters  
- Steps:
  1. Click Add New
  2. Enter Title: "New Item"
  3. Enter Route: "new item!" (with space and !)
  4. Click Save
- Expected: Error "Route can only contain letters, numbers, and hyphens"
- Data Check: No DB insert

Test Case 7: Validation - Duplicate Route
- Steps:
  1. Create item with Route: "settings"
  2. Try to create another item with Route: "settings"
  3. Click Save
- Expected: Error "Route already exists in this category"
- Data Check: Only one item with route "settings"

Test Case 8: Title Too Long
- Steps:
  1. Click Add New
  2. Enter Title with 150 characters
  3. Click Save
- Expected: Error "Title must be 100 characters or less"
- Data Check: No DB insert

SECURITY TESTS:

Test Case 9: Non-Admin Cannot Create
- Steps:
  1. Login as regular user (not admin)
  2. Navigate to /admin/menu
- Expected: 403 Forbidden page or redirect to dashboard
- No access to Add button

Test Case 10: Non-Admin Cannot Edit
- Steps:
  1. Login as regular user
  2. Try direct API call: PUT /api/menu/items/123
- Expected: 403 Forbidden response
- Data Check: Item unchanged in DB

Test Case 11: Authorization - User Can Only Edit Own Items
- Steps:
  1. Admin A creates item "Team A Tasks" (created_by = Admin A)
  2. Admin B tries to edit that item
- Expected: 
  - If permission model is "only creator can edit": 403 Forbidden
  - Ensure updated_at reflects who actually edited
- Data Check: DB shows who last edited

INTEGRATION TESTS (Multiple components together):

Test Case 12: Create, Edit, Then Disable Same Item
- Steps:
  1. Create new item
  2. Edit it once
  3. Disable it
- Expected: All operations succeed, counter correct at each step, item state consistent
- Data Check: created_by, updated_at, disabled_at all correct

Test Case 13: Multiple Admins Create items Simultaneously
- Steps:
  1. Admin A starts creating item
  2. Admin B creates item before A finishes
  3. Admin A completes
- Expected: Both items appear, both saved successfully
- Data Check: Both in DB with correct timestamps

DATA VALIDATION TESTS (Rules enforced):

Test Case 14: Title Whitespace Trimming
- Input: "  Sales Menu  " (with leading/trailing spaces)
- Expected: Saved as "Sales Menu" (trimmed)

Test Case 15: Route Case Normalization
- Input: Route "Sales-Dashboard" 
- Expected: Stored as "sales-dashboard" (lowercase, consistent)

Test Case 16: Unique Constraint Per Category
- Create: "Menu A" with Route "home" in Category "main"
- Try: Route "home" in Category "sidebar"
- Expected: Second item succeeds (same route OK in different category)
```

### Why This Matters
**Without this**: Untested code, bugs slip to production, security holes, unhappy users  
**With this**: QA knows exactly what to test, nothing is missed, feature is production-ready

---

## How These Responsibilities Flow Together

```
USER STORY INPUT
    ↓
DESIGN TEAM
  ├─ Defines screens, components, layout
  └─ Output → "Here are 3 screens and their components"
    ↓
FRONTEND TEAM (receives Design spec)
  ├─ Builds those exact screens and components
  ├─ Defines what APIs they'll need
  └─ Output → "I'll make these components and call these endpoints"
    ↓
BACKEND TEAM (receives Frontend spec)
  ├─ Builds those exact APIs
  ├─ Implements data storage and validation
  └─ Output → "These endpoints exist and accept/return this data"
    ↓
QA TEAM (receives all specs)
  ├─ Tests that Design screens work
  ├─ Tests that Frontend components function
  ├─ Tests that Backend APIs work
  ├─ Tests that everything integrates
  └─ Output → "Feature is ready, tested, secure, performant"
    ↓
PRODUCTION
```

---

## What's Currently Broken

Your agents are outputting **generic placeholders** instead of the detailed deliverables above:

```
Current Output (BAD):
- Design: "concrete note"
- Frontend: "concrete logic"
- Backend: "concrete validation item"
- Qa: "Positive test case: a valid scenario..."

Should Be (GOOD):
- Design: "Create Admin Dashboard table, Add/Edit modals, Counter widget"
- Frontend: "Build MenuTable, ItemForm, Counter components managing x items state"
- Backend: "Create POST /items, PUT /items/:id, PATCH /items/:id/disable endpoints"
- Qa: "Test: Admin creates item → appears in table, invalid route rejected, non-admin gets 403"
```

---

## The Fix

See [ACTION_PLAN.md](ACTION_PLAN.md) for how to configure your agents to produce the **real deliverables** shown above.

