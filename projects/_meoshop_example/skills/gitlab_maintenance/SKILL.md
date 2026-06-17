---
name: GitLab Maintenance
description: Analyze, organize, and clean up GitLab issues and branches to maintain a healthy project backlog.
---

# GitLab Maintenance Skill

This skill allows Masri to act as a "Gardener" for the GitLab project, ensuring the backlog remains relevant and the repository clean.

## Capabilities

### 1. Backlog Audit
Analyze the current list of open tickets to identify:
-   **Stale Tickets**: Issues created long ago without recent activity.
-   **Low Value Ticket**: Issues with no description, vague titles (e.g., "Test", "Fix"), or no meaningful content.
-   **Duplicates**: Issues with very similar titles.
-   **Already Done**: Tickets that appear to be implemented but are still open.

### 2. Branch Cleanup (Planned)
Identify branches that are:
-   Merged but not deleted.
-   Stale/Abandoned (no commits for > 3 months) and not associated with an open ticket.

## Usage

### Run Ticket Audit
To generate a report of the current backlog state:
```bash
python3 .agent/skills/gitlab_maintenance/scripts/audit_tickets.py
```

### Review Guidelines
When reviewing tickets, apply the following classifications:
-   **CLOSE**: Irrelevant, Duplicate, or "Done".
-   **NEEDS_INFO**: Description is empty or unclear.
-   **MERGE**: Should be combined with another ticket.

## Workflows

### Audit of Complex Tickets ("Sammeltickets")
For tickets with many comments and sub-tasks (e.g. Release Tickets), follow this process:
1.  **Batch Analysis**: Read comments in chunks (e.g. 5-10 items). Script this using `fetch_issue_comments.py`.
2.  **Verify Status**: For each comment, determine:
    *   Is it resolved? (Commit/Reply confirms fix) -> Mark as DONE.
    *   Is it irrelevant? -> Mark as IGNORE.
    *   Is it open? -> Mark as OPEN.
3.  **Cross-Reference**: For OPEN items, check if a *separate* ticket already exists.
    *   Use `list_issues "keyword"` to find matches.
    *   If found: Link the separate ticket in the Sammelticket summary.
    *   If not found: Create a new ticket OR decide to fix it immediately (Hotfix).
4.  **Summary Update**: Maintain a single "Status Note" in the Sammelticket that lists the status of every reported sub-issue.
5.  **Close**: Once all sub-issues are either "Resolved" or "Linked to another Ticket", close the Sammelticket.

