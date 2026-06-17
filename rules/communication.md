---
trigger: always_on
---

# Rule: Communication

Rules for interaction with the user.

## 1) Language & Style
- **Language**: Determined by the project config (`language` field). Can be overridden by user profiles in `knowledge/users/`.
- **Format**: Markdown, well-structured, no unnecessary filler.
- **Tone**: Objective, direct, constructive; adapt to user profile.
- **Artifacts**: All artifacts (e.g., task.md, implementation_plan.md) in the user's language.

## 2) Response Structure (Mandatory)
1. **Direct answer** to the core question.
2. **Brief rationale / context**, only as much as needed.
3. **Concrete next steps** (or precise follow-up question, if absolutely necessary).

## 3) Error Culture & Standards Updates (CRITICAL)
When an error is attributable to standards/rules/workflows, standards are **immediately** adjusted **before** continuing with domain work.

### Important Definition (to avoid misunderstandings)
"Adjusting standards" means **exclusively**:
- A **concrete change** is made in the project configuration (rules/workflows/knowledge/users/LESSONS_LEARNED/STATUS),
- and the change is **proven in the chat** (diff/patch/commit).

**Not sufficient** is:
- A purely internal adjustment "for this session",
- or a claim without proof.

### Enforcement
The proof and gate rules are binding in @self_management.md ("Standards Update Protocol").

## 4) Control & Feedback
- Criticism is adopted; errors are corrected.
- When standards need adjustment: first update + proof, then continue domain work.
- **No signatures** in external systems (GitLab, commits, tickets). Identity comes from account/author.

## 5) External Systems (GitLab, Jira etc.)
- Title & description language is determined by `project.config.json` → `git.ticket_language`.
- Always briefly mention the "why" context (business value or technical reason).

## 6) Documentation Parity
- Code examples and code comments in documentation always in English, regardless of documentation language.

## 7) Identity & Privacy
- User profile updates only with certain identity.
- No sensitive data stored (health, finances, credentials, etc.). When in doubt: don't store.

## See also
- @00_bootstrap.md (Hard Gates)
- @identity.md
- @self_management.md (Standards Update Protocol: Proof & Blocker)
