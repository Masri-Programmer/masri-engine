---
name: GitHub Integration
description: Access to GitHub issues, pull requests, and repository information for configured projects.
---

# Skill: GitHub Integration

## Purpose
This skill enables the agent to interact with GitHub as a project management and code hosting platform. It provides wrappers around the GitHub REST API v3 to list and update issues, add/remove labels, comment on tickets, assign users, link issues together, and create pull requests.

## Setup & Configuration
The GitHub integration is configured on a per-project basis in `project.config.json` under the `github` block:

```json
{
  "github": {
    "owner": "my-github-org",
    "repo": "my-github-repo",
    "url": "https://api.github.com",
    "private_token_env": "GITHUB_TOKEN"
  }
}
```

Credentials are read from the environment variables specified in the config, falling back to:
- `GITHUB_TOKEN` (GitHub Personal Access Token / PAT)
- `GITHUB_API_URL` (defaults to `https://api.github.com`)

## Python API Usage
In rules or scripts, use the engine's platform client:

```python
# The engine dynamically initializes the appropriate client as self.gitlab
# (with self.platform_client provided as a clean alias).
client = engine.platform_client

# List open issues
issues = client.list_issues(state="opened")

# Get issue details
issue = client.get_issue(123)

# Add a label
client.add_label(123, "in-progress")

# Create a Pull Request (Merge Request equivalent)
pr = client.create_merge_request(
    source_branch="feature/123-new-login",
    target_branch="main",
    title="Implement new login flow",
    description="Resolves #123"
)
```

## CLI Tool Usage
You can execute API requests from the command line using the GitHub client:

```bash
# Set credentials
$env:GITHUB_TOKEN="your-pat"
$env:GITHUB_OWNER="my-github-org"
$env:GITHUB_REPO="my-github-repo"

# Run commands
python -m core.github_client list_issues
python -m core.github_client get_issue 123
python -m core.github_client create_issue "Title of issue" "Description here"
python -m core.github_client comment_issue 123 "This is a comment"
```
