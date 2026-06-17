# Workflow: Ticket Analysis & Preparation

This workflow complements the `masri_development` skill with detailed operational steps.

## 1. Initialization
1. **Identification**: Who is the client? (Check git config).
2. **Load Context**: Read `STATUS.md` and relevant `knowledge/` files.

## 2. Ticket Check
1. Use `gitlab_integration` to read the ticket.
2. Check: Is the description complete?
3. **Research**: Search for affected classes in the code (grep/find).
4. Determine Forgeron level: Is it a change in the `Definition`, `Configuration`, or `Schema`?

## 3. Preparation for Implementation
1. Create `implementation_plan.md`.
2. Initialize `task.md`.
3. Create feature branch: `feature/#ID-shortname`.

## 4. Communication
1. Confirmation to the user (in the correct language/style).
2. Set status in GitLab to `Doing`.
