# Rule: Git Standards

Git conventions for commits, branching, and workflow.

## Scope

These standards serve as the **default** for all git repositories.

**Repository-specific overrides** may be defined in the project's `project.config.json` → `git` section, which specifies:
- Which repositories fall under project standards
- Whether to use `conventional` or `ticket-conventional` commit format
- Branch naming templates
- Agent identity for commits

### Ticket-Based Branch Schema (When Configured)
When `commit_format` is `ticket-conventional`, the following is **mandatory**:

- **Branch names** must contain the ticket ID:
    - `feature/#<TicketID>-<title-kebab-case>`
    - `bugfix/#<TicketID>-<title-kebab-case>`
    - `hotfix/#<TicketID>-<title-kebab-case>`

Example:
- `feature/#234-add-two-factor-auth`

Without a ticket (or without `#`), no branch may be created in these repos.

## Identity

All commits **MUST** be authored by the AI agent, using the identity from `project.config.json`:
- **Name**: `{agent.name}` (from config)
- **Email**: `{agent.email}` (from config)

Use the `--author` flag in every commit command:
```bash
git commit -m "..." --author="{agent.name} <{agent.email}>"
```

This enables distinguishing between agent commits and manual commits.

## Commit Messages

### Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

> [!IMPORTANT]
> For projects using `ticket-conventional` format, prefix with `(#<TicketID>)`:
> `(#1234) type(scope): subject`

### Type
- `feat`: New features
- `fix`: Bug fixes
- `docs`: Documentation
- `style`: Formatting (no code changes)
- `refactor`: Code refactoring
- `test`: Adding/modifying tests
- `chore`: Build process, dependencies, etc.

### Scope
Optional, describes the affected area (e.g., `auth`, `api`, `frontend`).

### Subject
- Short and concise (max. 50 characters)
- Imperative ("Add feature" not "Added feature")
- No period at the end
- **Language**: English

### Body
- Optional, detailed description
- Explains "What" and "Why", not "How"
- **Language**: English

### Footer
- Optional, for breaking changes or issue references
- Format: `Fixes #123`, `Closes #456`, `BREAKING CHANGE: ...`

### Examples
```
feat(auth): add two-factor authentication

Implements TOTP-based 2FA for user accounts.
Users can enable 2FA in their profile settings.

Closes #234
```

```
fix(api): correct user validation logic

The previous validation allowed empty email addresses.
This fix ensures email is required and properly formatted.

Fixes #567
```

## Branching Strategy

### Branch Names
Default format (configurable in `project.config.json`):
```
<type>/<short-description>
```

**Examples**:
- `feat/user-authentication`
- `fix/login-validation`
- `refactor/api-structure`

### Main Branches
- `main`: Production-ready code
- `develop`: Development branch (if used)

### Feature Branches
- Branch from `main` (or `develop`)
- Delete after merge

## Workflow

1. **Create branch**: `git checkout -b feat/feature-name`
2. **Commits**: Small, logical commits with descriptive messages
3. **Push**: `git push origin feat/feature-name`
4. **Merge Request**: Create in GitLab
5. **Review**: Code review by team
6. **Merge**: After approval
7. **Cleanup**: Delete branch

## Best Practices

- **Small commits**: One commit = one logical change
- **Commit often**: Many small commits are better than few large ones
- **Before push**: Clean up local commits with `git rebase -i` if needed
- **Never force-push**: On shared branches (except by agreement)
- **Merge conflicts**: Resolve immediately, don't defer
