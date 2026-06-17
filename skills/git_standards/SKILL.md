---
name: Git Standards
description: Standards and conventions for git usage, commit messages, and branching in this project.
trigger: repository_specific
repositories:
  - /var/www/html/meoshop
  - /var/www/html/meoshop/vendor/forgeron/**
  - /var/www/html/meoshop/vendor/meo/**
---

# Git Standards and Workflow

This skill documents the mandatory standards for using Git in this project. You must verify your actions against these rules before performing git operations.

## Scope

This skill applies **ONLY** to commits in the following repositories:
- **MEO-Shop main project** (`/var/www/html/meoshop`)
- **Forgeron packages** (`/var/www/html/meoshop/vendor/forgeron/*`)
- **MEO packages** (`/var/www/html/meoshop/vendor/meo/*`)

**NOT applicable to**:
- `.agent` repository (uses `code_standards/git.md`)
- Other vendor packages
- Personal repositories

**How to check**: Use `git rev-parse --show-toplevel` to determine the repository root, or use the helper script at `scripts/detect_repository.sh`.

## Maintenance
*   **Self-Update**: If you receive new instructions regarding git standards or identify missing rules, you **MUST** update this file immediately.

## Identity
All commits **MUST** be authored by the AI agent:
*   **Name**: `Masri`
*   **Email**: `masri@aureon.de`

To achieve this, use the `--author` flag in every commit command:
```bash
git commit -m "..." --author="Masri <masri@aureon.de>"
```

> [!IMPORTANT]
> **COMMON MISTAKE**: Agents often forget the `--author` flag or the Ticket ID.
> You **MUST** check your command against the pattern `(#<TicketID>) <type>(<scope>): <subject>` **AND** include `--author="Masri <masri@aureon.de>"` in EVERY commit command.

## Commit Messages

### Format
All commit messages **MUST** follow this format:

**Pattern:**
```
(#<TicketID>) <type>(<scope>): <subject>

<body>

<footer>
```

**Example:**
```
(#1457) fix(checkout): correct button click handler

The checkout button was not triggering the order submission
due to incorrect event binding.

Fixes #1457
```

### Components

#### Ticket ID (Required)
- Always include the numeric ID of the GitLab issue you are working on
- Format: `(#1457)` at the beginning of the commit message
- If no ticket exists, create one first or use `(#0)` for emergency fixes

#### Type (Required)
- `feat`: New features
- `fix`: Bug fixes
- `docs`: Documentation
- `style`: Formatting (no code changes)
- `refactor`: Code refactoring
- `test`: Add/change tests
- `chore`: Build process, dependencies, etc.

#### Scope (Optional)
- Describes affected area (e.g., `auth`, `api`, `checkout`, `frontend`)
- Use kebab-case

#### Subject (Required)
- Short and concise (max. 50 characters after Ticket ID and Type)
- Imperative ("Fix bug" not "Fixed bug")
- No period at the end
- **Language**: English

#### Body (Optional)
- Detailed description of changes
- Explains "What" and "Why", not "How"
- **Language**: English

#### Footer (Optional)
- For breaking changes or issue references
- Format: `Fixes #123`, `Closes #456`, `BREAKING CHANGE: ...`

### More Examples
```
(#1234) feat(auth): add two-factor authentication

Implements TOTP-based 2FA for user accounts.
Users can enable 2FA in their profile settings.

Closes #1234
```

```
(#5678) refactor(api): restructure user endpoints

Consolidates user-related endpoints into a single controller
for better maintainability.

Fixes #5678
```

## Branching

### Naming Convention
Branches must strictly follow this schema:
```
feature/#<TicketID>-<Title-Kebab-Case>
```

**Examples:**
- `feature/#1457-fix-checkout-button`
- `feature/#1234-add-two-factor-auth`
- `hotfix/#5678-critical-payment-bug`

**Rules:**
-   Start with `feature/` (or `hotfix/`, `bugfix/` as appropriate)
-   Include the `#` followed by the Ticket ID immediately after the slash
-   Include the `#` followed by the Ticket ID immediately after the slash
-   Use kebab-case for the title

> [!WARNING]
> **CRITICAL**: Before creating a branch, ALWAYS check your current repository root with `git rev-parse --show-toplevel`.
> If you are working on a Vendor Package (e.g. `forgeron`), you MUST be in that package's directory (e.g. `vendor/forgeron/navigation`), NOT in the main project root!
> Do NOT create branches in `meoshop` for tickets belonging to `forgeron` projects.

## Usage
When preparing a commit, always check if you have a relevant Ticket ID. If you were assigned a task via the `gitlab_integration` skill, use that ID.

```bash
# Example
git commit -m "(#1457) fix(checkout): correct button click handler" --author="Masri <masri@aureon.de>"
```

## See Also
- @../../rules/code_standards/git.md - General Git standards (for other repositories)
- @../gitlab_integration/SKILL.md - GitLab integration for ticket management
