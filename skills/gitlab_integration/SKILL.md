---
name: Gitlab Integration
description: Access Gitlab issues, merge requests, and project information for MEO-Shop on git.meo-media.de.
---

# Gitlab Integration Skill

This skill allows you to interact with the MEO-Media Gitlab instance to retrieve information about projects.

## Configuration
The configuration is stored in `.agent/skills/gitlab_integration/config.json`.
- **Default Project ID**: 5 (MEO-Shop)
- URL: https://git.meo-media.de
- Token: The `private_token` in `config.json` determines the identity used for API actions (Comments, Assigning) AND Git over HTTPS.

> [!IMPORTANT]
> The Git Commit Author (set via `git config` or `--author`) is separate from the GitLab API Actor.
> To ensure actions appear as "Masri", the `config.json` MUST contain Masri's Personal Access Token.
> If you encounter "Ben Haeseler mentioned in commit" where it should be Masri, the Token is likely Ben's.

## Multi-Project Support

You can access **any GitLab project** by adding `--project_id <id>` to any command:

**Known Project IDs**:
- **5** - MEO-Shop (default)
- **29** - Forgeron

**Example**:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issues "Performance" --project_id 29
```

## Usage

The primary interaction is through the python script `scripts/query_gitlab.py`.

### List Open Issues
To see a list of the most recent open issues:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issues
```
To search for issues with a keyword:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issues "search term"
```

### List Assigned Issues
To see issues assigned specifically to you:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_assigned_issues
```

### Get Issue Details
To get the description and details of a specific issue by its Internal ID (IID):
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py get_issue <iid>
```
Example:
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py get_issue 1454
```

### Update Issues
You can add/remove labels or assign users.

**Add a Label (e.g. "Doing"):**
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py update_issue 1457 add_label "Doing"
```

**Assign a User:**
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py update_issue 1457 assign_user "Max"
```

### Add Comment
To add a comment / note to an issue:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py comment_issue 1457 "Fixed in commit 123456."
```

### Edit Comment
To edit an existing comment / note:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py edit_comment <iid> <note_id> "New text content"
```

### Update Issue Description
To update the main description of an issue:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py update_issue_description <iid> "New description text"
```

### Update Issue Title
To update the title of an issue:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py update_issue_title <iid> "New Title"
```

### Reply to Discussion
To reply to a specific discussion thread:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py reply_discussion <iid> <discussion_id> "Reply text"
```

### User Information
To search for users:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_users "search term"
```

To get full user details by ID:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py get_user <user_id>
```

To list issues created by a user:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_user_issues <user_id>
```

To list all non-system notes/comments for a specific issue:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py list_issue_notes <iid>
```

### Link Issues
To link two issues together as related items:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py link_issues <source_iid> <target_iid>
```
Example:
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py link_issues 1434 1225
```
This will create a "related to" link from issue #1434 to issue #1225.

### Cross-Project Operations

**Create Issue in Specific Project:**
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py create_issue_in_project <project_id> "Titel (DE)" "Beschreibung"
```

**Update Issue Content in Specific Project:**
```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py update_issue_content_in_project <project_id> <iid> "Neuer Titel" "Neue Beschreibung"
```

**Link Issues Across Projects:**
```bash
# Link Issue #11 (Project 29) to Issue #1450 (Project 5)
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py create_issue_link 29 11 5 1450
```

## Extending the Skill
When you encounter a task that requires more Gitlab interaction (e.g., fetching Merge Requests, commenting on issues, or reading file content via API), you should:
1.  Update `scripts/query_gitlab.py` to add a new function/command.
2.  Add a standard wrapper function in the script to handle the arguments.
3.  Update this `SKILL.md` to document the new capability.

## Notes
- The usage of `run_command` is preferred for these interactions.
- Ensure you have read access (Guest role verifies this).

## Rules
- **Language**: Ticket titles and descriptions MUST be in **German**. This is a strict project rule.
