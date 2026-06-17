# Project Insights & Lessons Learned (GitHub Meta-Knowledge)

This document captures strategic insights gained during project work. They serve as guidelines for future agents.

## 1. Data Integrity & Hallucination Prevention

### Outdated Structures (Legacy Trap)
- **Insight**: Always verify file paths and structures against the actual filesystem before making assumptions.
- **Consequence**: When in doubt, list the directory contents first.

## 2. Structure & Separation of Concerns

### Meta vs. Content
- **Insight**: Process instructions (`workflows/`) and standards (`rules/`) should be free of domain-specific facts. Skills and knowledge may contain domain facts.
- **Consequence**: Rules define **HOW** we work. Knowledge defines **WHAT** we know.

## 3. Process Discipline
- **Insight**: Updating rules/knowledge must not be deferred. It must happen **immediately** when an insight is gained.
- **Consequence**: After every significant discovery, update documentation before continuing the task.
