# Automatically Generated Workflows (Learned Workflows)

## Concept

After successful manual execution of a repeatable task, the agent can automatically generate a workflow. This enables the **"learning" of local processes** by synthesizing the conversation history.

## When are workflows automatically generated?

The agent checks after task completion whether the following criteria are met:

1. **Manual Execution**: The task was executed manually with the agent.
2. **Repeatability**: The task is repeatable and has clear steps.
3. **Complexity**: The task is complex enough to benefit from a workflow (> 3 steps).

## Process

1. **Agent Suggestion**: After task completion, the agent suggests a generated workflow via `notify_user`.
2. **User Review**: The user reviews the proposed workflow.
3. **Approval**: Upon approval, the workflow is saved in `workflows/learned/`.
4. **Usage**: The workflow can immediately be used via a slash command.

## Naming Convention

```
YYYY-MM-DD_learned_taskname.md
```

**Examples**:
- `2026-02-06_learned_gitlab-issue-cleanup.md`
- `2026-02-10_learned_forgeron-component-creation.md`

## Structure

Automatically generated workflows follow the standard workflow structure:

```markdown
---
description: Short description (automatically generated)
---

# Workflow Title

## Context
Short explanation of when this workflow should be used.

## Steps

1. Step 1
2. Step 2
3. ...

## Notes
Optional notes or variations.
```

## Best Practices

1. **Review Before Approval**: Always review the generated workflow and adjust if necessary.
2. **Generalization**: Replace specific details (e.g., ticket numbers) with placeholders.
3. **Documentation**: Add context and notes for future usage.
4. **Iteration**: Learned workflows can be refined later.

## Example Workflow

```markdown
---
description: Cleanup and organization of GitLab issues
---

# GitLab Issue Cleanup

## Context
This workflow is used to analyze, organize, and clean up GitLab issues.

## Steps

1. Load GitLab Integration (`/skills/gitlab_integration`)
2. Retrieve open issues and sort by priority
3. Identify and mark duplicates
4. Close outdated issues (with a comment)
5. Update labels
6. Create summary

## Notes
- When in doubt: Ask the user before closing issues.
- Use labels according to project standards.
```

## Further Information

- [Workflows](../README.md)
- [Rules: Self Management](../../rules/self_management.md)
- [Official Antigravity Documentation](https://antigravity.google/docs/rules-workflows)
