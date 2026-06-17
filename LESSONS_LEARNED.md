# Project Insights & Learning Effects (Meta-Knowledge)

This document records the strategic insights gained during the project work. They serve as a guideline for future agents.

## 1. Data Integrity & Hallucination Prevention

### Obsolete Structures (Legacy Trap)
- **Insight**: Previous versions of the project used top-level directories such as `context/` or `skills/`. These have been fully integrated into `.agent/` (`standards/`, `processes/`).
- **Consequence**: Searching for `context/` or `skills/` in the root directory is an error. Work must be done exclusively in `.agent/` when needed.

## 2. Structure & Separation of Concerns

### Meta vs. Content
- **Insight**: Process instructions (`.agent/workflows/`) and standards (`.agent/rules/`) should be free of content-related facts. Skills (`.agent/skills/`) and knowledge (`.agent/knowledge/`) may contain content-related facts.
- **Consequence**: `.agent` defines **HOW** we work. The knowledge base (`docs/knowledgebase/`) defines **WHAT** we know. Skills define how we can apply our knowledge.

### Rules vs. Workflows vs. Skills (2026-02-06)
- **Insight**: Antigravity clearly distinguishes between Rules (Prompt-Level: HOW TO BE), Workflows (Trajectory-Level: WHAT TO DO), and Skills (specialized capabilities with scripts). The previous mixing in "Skills" led to confusion.
- **Consequence**: 
  - **Rules** (`rules/`): Identity, standards, behavior → "HOW the agent should BE"
  - **Workflows** (`workflows/`): Processes, procedures, sequences → "WHAT the agent should DO"
  - **Skills** (`skills/`): Complex capabilities with scripts/resources → Specialized tools
  - Clear separation for better maintainability and clarity.

## 3. Technical Pitfalls & Optimizations

### Forgeron: DedicatedBelongsToMany
- **Insight**: The `DedicatedBelongsToMany` relation leads to duplicate queries during eager loading (`with()`) because `match()` repeats the query.
- **Consequence**: An internal cache in the relation object (`$pivotResults`) is necessary to prevent this. See `.agent/knowledge/forgeron/optimizations.md`.

### Forgeron: HasRolesAndPermissions
- **Insight**: `getAssignedRolesAttribute` queries the 'guest' role on every request, which is unnecessary for logged-in users.
- **Consequence**: Use a static cache (`Role::getCachedRole`) to avoid redundant DB calls.

## 4. Process Discipline (Autonomous Learning)
- **Insight**: Updating rules/knowledge must not be postponed ("only at the end of the session"). It must happen **immediately** as soon as an insight is gained (see `rules/self_management.md`).
- **Consequence**: Immediately update the documentation after every significant "Aha moment" (bug found, standard violated) before continuing the task.

### Workflow Adherence (Planning)
- **Insight**: The workflow `implementierung_planen.md` strictly dictates that `implementation_plan.md` contains a **logbook** and a **Proposed Changes** section. In addition, a **copy** MUST be saved in `docs/plans/` **BEFORE** the review starts.
- **Consequence**: No "shortcuts" when creating a plan. The structure is not optional.
- **Insight**: Branch creation (EXECUTION phase) must NEVER occur before the explicit "Go" from the user (Review Phase).
- **Consequence**: Strict sequential behavior: Plan -> Copy -> Review -> Approval -> Branching.

## 5. Multi-Repo & Git Workflow

### Repository Check Before Branching
- **Insight**: It has happened that a branch for a vendor package was created in the main project.
- **Consequence**: Before running `git checkout -b`, ALWAYS check where you are (`git rev-parse --show-toplevel`). Tickets for Forgeron belong in the Forgeron repo!

### Multi-Repo Ticket Strategy (Prinect Package)
- **Insight**: Changes in vendor packages (e.g., `meo/prinect`) strictly require a separate ticket in the respective project (do not use the main project ticket!).
- **Consequence**: 
  1. Create a ticket in the package project (must be in GERMAN!).
  2. Reference the main ticket in the main project.
  3. The commit message must reference the package ticket (`(#11) Fix...`).

### Git Identity in Submodules
- **Insight**: Submodules/packages inherit the global Git config of the user (`~/.gitconfig`) unless explicitly configured otherwise. This leads to commits under the wrong name (e.g., "Ben" instead of "Antigravity").
- **Consequence**: ALWAYS use the `--author` flag for EVERY commit, as defined in `rules/code_standards/git.md`. This is safer than local config changes.