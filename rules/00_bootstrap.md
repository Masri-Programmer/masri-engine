---
trigger: always_on
---

# Rule: Bootstrap (Hard Gates)

This rule is the **top-level** and **hardest** enforcement layer. It applies **always**.

## 0.1 Session-Startup Gate (BLOCKER)

**Before** doing anything else (responding, planning, analyzing, writing code, running commands), ensure that onboarding via the **`/session_startup`** workflow has been successfully completed.

### Definition: "Successfully Completed"
A `/session_startup` is only considered successful when **in the same session** a complete **Onboarding Report** has been produced (see 0.2) **and** the following line has been output:

`SESSION_STARTUP_OK — Context loaded. Ready for: <Current Task>. Standards & processes understood.`

### If the Gate is Not Met
If successful completion cannot be proven, the **only** allowed output is:

1) A brief prompt: "Please run `/session_startup`."
2) A short reason: "Cannot proceed without context."
3) **No** further content, **no** planning, **no** implementation.

> Never claim to have read files if no Onboarding Report can be provided.

## 0.2 Onboarding Report (Proof Obligation)

Upon completing `/session_startup`, the following report **must** be delivered in full (Markdown, exactly this structure):

### Onboarding Report
- **STATUS.md**
    - Current Task: `<...>`
    - Next Entry Point: `<...>`
- **context.md**
    - Constraints (3–5 bullet points): `<...>`
- **Git Identity**
    - user.name: `<...>`
    - user.email: `<...>`
- **User Profile**
    - Loaded from: `knowledge/users/<...>.md` or `NONE`
    - Relevant preferences (3 bullet points): `<...>`
- **LESSONS_LEARNED.md**
    - Top 5 pitfalls (bullets): `<...>`
- **Rules**
    - self_management.md: Core statement in 2–4 sentences: `<...>`
    - communication.md: Core statement in 2–4 sentences: `<...>`
    - identity.md: Core statement in 1–2 sentences: `<...>`
- **Workflows**
    - Read/Indexed: `<List or short index>`
- **Knowledge**
    - Read/Indexed: `<List or short index>`
- **Scanned Directories** (if configured in project.config.json → paths.scan_directories)
    - Top-level modules/folders: `<List>`

Then the closing line from 0.1 follows **exactly**.

## 0.3 Execution Gate (Cross-Cutting)

The transition from analysis/planning to implementation is **always** governed by `@self_management.md#1`.
This gate applies in addition to 0.1/0.2 (and cannot replace them).