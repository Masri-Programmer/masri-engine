---
description: Performs a comprehensive project check to load context optimally (best results).
---

1. Read the @STATUS.md to understand the current state of affairs.
2. Read the @ONBOARDING.md to internalize the fundamental rules of the project.
3. Run `git config user.name` and `git config user.email` to identify the current user.
4. Load the corresponding user profile from `.agent/knowledge/users/`.
5. Read the @LESSONS_LEARNED.md to avoid known pitfalls.
6. Scan the directory structure of `vendor/forgeron/` to get a feel for the installed modules.
7. Report to the user: "Context loaded. I have fully understood the project and am ready for the next task."
8. **Activate Logging (MANDATORY)**:
    -   Run the workflow `.agent/workflows/log_chat_turn.md` to log this turn as **Turn 0001**.
    -   From Turn 0002 onward, the rule `rules/logging.md` applies: every turn is automatically logged.
