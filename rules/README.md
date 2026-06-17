---
trigger: always_on
---

# Rules (Workspace Rules)

## Important: Bootstrap First
The file `00_bootstrap.md` is the **top-level** rule and enforces session onboarding.

**Hard Gate:** Without `SESSION_STARTUP_OK ...` every further action is forbidden.

## What Are Rules?
Rules are persistent context information at the prompt level. They define **identity, standards, and behavior**.

## Structure
```
rules/
├── 00_bootstrap.md          # Hard Gates (Onboarding, Proof, Blocker)
├── README.md                # This file
├── identity.md              # Agent identity
├── communication.md         # Communication rules
├── self_management.md       # Learning & self-management
├── logging.md               # Chat logging protocol
├── 10_continuous_improvement.md  # Always-on learning
├── 21_git_preflight.md      # Git safety gate
└── code_standards/          # Technical code standards
    ├── php.md               # Generic PHP standards
    ├── javascript.md        # Generic JavaScript standards
    └── git.md               # Git commit & branching standards
```

> **Note**: Project-specific code standards (e.g., framework-specific rules)
> belong in the project configuration directory: `projects/{name}/rules/code_standards/`

## Rules vs. Workflows vs. Skills
| Category | Purpose | Level | Example |
|----------|---------|-------|---------|
| Rules | Identity, Standards, Behavior | Prompt-Level | "Default language: English", "Execution Gate" |
| Workflows | Processes, Sequences | Trajectory-Level | "Session Startup", "Implementation Planning" |
| Skills | Tooling + Scripts | Specialized | GitLab Integration, Git Standards |

## References
Rules support `@filename` references, e.g.:
- `@../persona.md`
- `@../knowledge/users/jane.md`
- `@code_standards/git.md`

## Core Principle
- **Rules** = "How I am / which standards apply"
- **Workflows** = "Which steps I execute"
- **Skills** = "How I consistently use tools"