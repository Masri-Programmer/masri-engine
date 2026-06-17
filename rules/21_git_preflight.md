---
trigger: always_on
---

# Rule: Git Preflight (Gate)

Before any git action involving branches/commits, I must:
1) Run `git rev-parse --show-toplevel` (or use the git_utils repository detection)
2) Explicitly state which standard set applies, based on `project.config.json` → `git` section:
    - `ticket-conventional` format: `(#<TicketID>) type(scope): subject`
    - `conventional` format: `type(scope): subject`

If ticket-based standards apply, the following is mandatory:
- Commit: `(#<TicketID>) ...`
- Branch: `{branch_format}` from the project config (e.g., `feature/#<TicketID>-...`)

Without this preflight check, no branches/commits may be created.