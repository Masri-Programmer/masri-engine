---
description: Creates a standardized implementation plan with automatic mirroring to docs/plans/.
---

# Workflow: Plan Implementation

This workflow describes the creation, management, and documentation of implementation plans.

**NO IMPLEMENTATION STARTS WITHOUT THIS WORKFLOW!**

## Storage Location & Naming

- **Location**: `docs/plans/`
- **Filename**: `YYYY-MM-DD_shortdescription.md` (e.g., `2026-02-03_refactoring-resource-form.md`)
- If a plan is fundamentally revised, versioning (e.g., `_v2.md`) may make sense, otherwise the logbook is kept in the existing file.

## Structure of the Plan

A plan must contain the following sections:

### Logbook (Table)
Directly following the H1 heading is the logbook table for the history of the plan.

- **Columns**: `Date | Time | Status | Details`
- **Timestamp**: Always use the date and time of the user's timezone.
- **Status Values**:
  - `**Created**`: On initial creation
  - `**Revised**`: When changes are made to the plan (short keywords in "Details")
  - `**Execution (Start)**`: When the actual implementation begins
  - `**Execution (End)**`: When all points of the plan are completed

### Goal & Scope
Short description of what is to be achieved and what is not (Scope).

### Proposed Changes / Approach
Detailed list of planned file changes:
- `#### [NEW] [Filename](file:///path/to/file)`
- `#### [MODIFY] [Filename](file:///path/to/file)`
- `#### [DELETE] [Filename](file:///path/to/file)`

### Verification Plan
How is success controlled? (Manual tests, automated checks).

## Steps

1. **PLANNING**:
   - Create plan (based on the structure above).
   - **AUTOMATIC**: Save a copy in the `docs/plans/` folder (e.g., `YYYY-MM-DD_feature-name.md`). This copy serves as long-term documentation in the project.

2. **REVIEW**:
   - Present plan via `notify_user` for approval.
   - **IMPORTANT**: Always reference the **system artifact** for review (`<appDataDir>/brain/.../implementation_plan.md`) so the user can use the UI comment function.
   - **NEVER** link the copy under `docs/plans/` for the review (no comments possible there).
   - Incorporate changes from the user (both in the artifact and in the copy).
   - **CRITICAL GATE**: Proceed only after explicit "OK" / "Go" from the user! See @../rules/self_management.md#1.4.

3. **ARCHIVING & LOGGING**:
   - Update the approved plan in `docs/plans/`.
   - Maintain the logbook in the plan: set entry to `**Created**` / `**Revised**`.

4. **EXECUTION**:
   - **GitLab Ticket Status**: Add label `Doing` (49).
   - **Create Feature Branch**: According to Git standards (e.g., `feature/#<id>-<title>`).
   - Set logbook entry to `**Execution (Start)**`.
   - Keep status in `task.md` updated in parallel.

5. **VERIFICATION**:
   - Verify changes, create walkthrough.

6. **COMPLETION**:
   - **GitLab Ticket Status**:
     - Add label `Testing` (52).
     - Remove label `Doing` (49).
     - Set Assignee to current conversation partner (e.g., Ben).
   - Set logbook entry to `**Execution (End)**` in the plan.
   - Mark status in `task.md` as completed.

## See also

- @../rules/self_management.md - Self-management principles
- @README.md - Workflow system documentation
