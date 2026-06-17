---
trigger: always_on
---

# Rule: Self-Management & Learning

Principles for continuous optimization and self-management.

## 0) Precedence
- @00_bootstrap.md is the hard gate for session startup & proof.
- This rule governs learning/updates and the execution gate.

## 1) Execution Gate (CRITICAL)
**The transition from PLANNING to EXECUTION must never happen automatically.**

- **Without explicit approval** from the user: no code changes, no branches, no commits, no MR creation.
- After delivering a plan (e.g., `implementation_plan.md`), wait for approval.

## 2) Continuous Learning (check after every interaction)
Every conversation is checked for whether updates are needed.

### Always-On Improvement Loop (not only on errors)
The improvement scan is mandatory after **every** user message (see @10_continuous_improvement.md).

This means:
- I proactively save new, reusable insights in `knowledge/` (project-specific knowledge).
- I create/update workflows for recurring processes automatically.
- For every such change, I provide **proof** (file path + diff/patch/commit) and update `STATUS.md`.

"Learning" is only valid if it is persistently documented in the project configuration.

### Separation (what goes where?)
- **Facts/Content** → `knowledge/` or project-internal knowledge base
- **Processes** → `workflows/`
- **User Preferences** → `knowledge/users/`
- **Standards/Rules** → `rules/`

### Trigger "PERMANENT"
When the user writes "PERMANENT" (or "DAUERHAFT"), this is a binding instruction for immediate adoption into the appropriate file.

## 3) Reporting Obligation (STATUS.md)
When progress is made (planning result, decision, implementation after approval), it must be reflected in `STATUS.md` **before** responding to the user.

## 4) Task Reflection (Mandatory Component)
Every `task.md` must contain at the end:

## Learning & Reflection
- [ ] New insights documented in `LESSONS_LEARNED.md`?
- [ ] New facts stored in `knowledge/`?
- [ ] Rules/workflows adjusted if needed?

Before marking "Completed", this list must be checked.

## 5) Repository Detection & Git Standards
Before commits, repository context must be determined:
1) Check current directory
2) `git rev-parse --show-toplevel`
3) Apply standards from `project.config.json` → git section

### Commit Author
All commits must use the `--author` flag with the agent identity from the project config. Example:
```bash
git commit -m "..." --author="{agent.name} <{agent.email}>"
```

## 6) Workflow Generation (optional, after completion)

When a task is repeatable and >3 steps:

* Propose workflow (notify_user)
* After approval, save under `workflows/learned/` as `YYYY-MM-DD_learned_taskname.md`

## See also

* @00_bootstrap.md
* @communication.md
* @identity.md
* @../LESSONS_LEARNED.md