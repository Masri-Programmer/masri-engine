# Skills

## What are Skills?

**Skills** are complex, specialized capabilities with their own scripts, resources, and tools. They extend the agent's capabilities for specific, technical tasks.

## Skills vs. Rules vs. Workflows

| Category | Purpose | Level | Example |
|-----------|-------|-------|----------|
| **Skills** | Complex capabilities with scripts | Specialized | GitLab Integration, Git Standards |
| **Rules** | Identity, standards, behavior | Prompt Level | "Communicate in English", "Use PSR-12 for PHP" |
| **Workflows** | Processes, procedures, sequences | Trajectory Level | "Plan Implementation", "Session Startup" |

## When is something a Skill?

A skill is appropriate when:

1. **Complexity**: The capability requires scripts, tools, or external resources.
2. **Specialization**: The capability is highly specialized (e.g., GitLab API integration).
3. **Autonomy**: The capability has its own files, scripts, and examples.

**Counterexamples** (do NOT belong in Skills):
- Simple code standards → `rules/code_standards/`
- Process flows → `workflows/`
- Identity/communication rules → `rules/`

## Structure of a Skill

```
skills/
└── skill_name/
    ├── SKILL.md           # Main documentation (REQUIRED)
    ├── scripts/           # Optional: Helper scripts
    ├── examples/          # Optional: Examples
    └── resources/         # Optional: Additional resources
```

### SKILL.md Format

```markdown
---
name: Skill Name
description: Short description
---

# Skill: Skill Name

## Purpose
What is this skill for?

## Usage
How is this skill used?

## Examples
Concrete application examples.

## Resources
Links to scripts, documentation, etc.
```

## Current Skills

### git_standards
Standards and conventions for Git usage, commit messages, and branching in this project.

### gitlab_integration
Access to GitLab issues, merge requests, and project information for MEO-Shop on git.meo-media.de.

### gitlab_maintenance
Analysis, organization, and cleanup of GitLab issues and branches to maintain a healthy project backlog.

### masri_development
Workflow and rules for autonomous ticket processing as "Masri".

## Usage in Workflows

Skills should be **used in workflows** but should **not be a hardcoded part** of them.

**Example**:
```markdown
---
description: Perform GitLab Issue Cleanup
---

# GitLab Issue Cleanup

## Steps

1. Load GitLab integration
   - Skill: `gitlab_integration`
   - Read documentation: `skills/gitlab_integration/SKILL.md`
2. Retrieve and analyze issues
3. Perform cleanup according to the `gitlab_maintenance` skill
4. ...
```

## Best Practices

1. **Modularity**: Skills should function independently of each other.
2. **Documentation**: SKILL.md must be complete and up-to-date.
3. **Referencing**: Reference in workflows via path, do not embed.
4. **Maintenance**: Regularly check skills for relevance.

## Further Information

- [Rules](../rules/README.md)
- [Workflows](../workflows/README.md)
