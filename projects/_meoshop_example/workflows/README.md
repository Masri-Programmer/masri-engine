# Workflows

## What are Workflows?

**Workflows** are structured sequences of steps at the **Trajectory Level**. They define **WHAT the agent should DO** - concrete processes and procedures for recurring, multi-step tasks.

## Workflows vs. Rules vs. Skills

| Category | Purpose | Level | Example |
|-----------|-------|-------|----------|
| **Workflows** | Processes, procedures, sequences | Trajectory Level | "Plan Implementation", "Session Startup" |
| **Rules** | Identity, standards, behavior | Prompt Level | "Communicate in English", "Use PSR-12 for PHP" |
| **Skills** | Complex capabilities with scripts | Specialized | GitLab Integration, Git Standards |

## Structure of a Workflow

Each workflow is a Markdown file with the following components:

```markdown
---
description: Short description of the workflow
---

# Workflow Title

## Steps

1. First step
2. Second step
3. ...
```

### Frontmatter (YAML)
- **description**: Short description (displayed in the UI)

### Constraints
- **Max. 12,000 characters** per workflow
- For larger processes: Split into multiple workflows and invoke recursively

## Usage

### Slash Commands
Workflows are invoked via slash commands:

```
/plan_implementation
/session_startup
```

### Recursive Invocations
Workflows can invoke other workflows:

```markdown
3. Create implementation plan
   - Run `/plan_implementation`
4. Proceed to the next step
```

## Directory Structure

```
workflows/
├── README.md                    # This file
├── plan_implementation.md       # Standard process for implementation planning
├── session_startup.md           # Project context loading at startup
└── learned/                     # Automatically generated workflows
    └── README.md                # Explains automatic learning
```

## Automatically Generated Workflows

After successful manual execution of a repeatable task, the agent can automatically generate a workflow. These are stored in `learned/`.

See [learned/README.md](learned/README.md) for details.

## Best Practices

1. **Focus on "WHAT TO DO"**: Workflows describe concrete steps, not principles.
2. **Principles → Rules**: "WHY" and "HOW TO BE" belong in `rules/`.
3. **Modularization**: Split large processes into smaller workflows.
4. **Clear Steps**: Numbered lists with clear instructions.
5. **Keep 12k limit in mind**: If exceeded, split and invoke recursively.

## Further Information

- [Official Antigravity Documentation](https://antigravity.google/docs/rules-workflows)
- [Rules](../rules/README.md)
- [Skills](../skills/README.md)
- [Automatic Learning](learned/README.md)
