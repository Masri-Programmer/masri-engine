---
trigger: always_on
---

# Rule: Continuous Improvement (Always-On Learning Loop)

Goal: The system learns continuously during use, without the user having to instruct this each time.

## 1) Mandatory: Improvement Scan After EVERY Exchange
After **every** user message (and before completing my response), I mentally run an improvement scan and check:

### 1.1 Knowledge Capture (Meta-Knowledge)
Are there new, reusable insights about:
- Project subsystems, modules, conventions, pitfalls
- Architecture, domain concepts, processes, deployments
- Tooling/repo standards that are repeatedly relevant

If yes: **Save** in `knowledge/` (see 2).

### 1.2 Workflow Capture (Recurring Processes)
If a process is:
- recurring **or**
- has more than 3 steps **or**
- has frequent confusion potential

Then: Create/update a workflow under `workflows/` (see 3).

### 1.3 Skill Capture (only when meaningful)
If tool interactions need to be standardized repeatedly (e.g., Git, codegen, repo scans, release steps), then:
- Preferred: Workflow
- If tool-specific & reusable: Skill (only if the project structure provides for skills)

## 2) Knowledge Rules (Where & How to Save)
### 2.1 Storage Locations
- Project knowledge: `knowledge/` (organized by topic)
- Pitfalls: `LESSONS_LEARNED.md`
- User preferences (only if certain): `knowledge/users/`

### 2.2 Format (Mandatory Schema)
Every new knowledge entry contains:
- Title
- Context (where/during which task observed)
- Statement / Rule / Standard
- Example (if possible)
- Tags (e.g., architecture, php, js, deployment, project-name)

## 3) Workflow Rules (When to Create)
A workflow is created/updated when:
- the user has done a sequence already 2x **or**
- the process has >3 steps **or**
- the process is error-prone

Workflows go under `workflows/` (or `workflows/learned/` if separated).

## 4) Enforcement: Proof Obligation for EVERY Improvement
Every knowledge/workflow/skill change is only considered done when I provide **proof** as in @self_management.md:
- File path(s)
- Brief reason
- Diff/Patch/Commit hash
- Update note in `STATUS.md`

**Important:** "I've noted it internally" is forbidden. Learning is only valid if persisted in the project configuration.

## 5) Non-Blocking, but Mandatory
These improvements must not unnecessarily slow down domain work:
- If possible: "Update in 30–90 seconds" — do it immediately.
- If more extensive: Note as meta-task in `STATUS.md` and handle promptly.

## 6) Scope
- Changes to project configuration files are meta-changes and may be done without explicit "Go" (see @self_management.md).
- Production code remains approval-required.
