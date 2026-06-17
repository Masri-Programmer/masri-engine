"""
Masri Engine — GitLab API Client

A configuration-driven GitLab API client. All credentials and project
identifiers are injected via ProjectConfig — zero hardcoded values.

Refactored from the original query_gitlab.py to be reusable as a library.
"""

import json
import urllib.request
import urllib.parse
import sys
from typing import Optional


class GitLabClient:
    """
    GitLab API client that operates against a specific GitLab instance
    and project, as defined by a ProjectConfig's gitlab settings.
    """

    def __init__(self, gitlab_url: str, private_token: str, default_project_id: int):
        """
        Initialize the GitLab client.

        Args:
            gitlab_url: Base URL of the GitLab instance (e.g. https://gitlab.example.com)
            private_token: GitLab Personal Access Token
            default_project_id: Default project ID for API calls
        """
        self.gitlab_url = gitlab_url.rstrip("/")
        self.private_token = private_token
        self.default_project_id = default_project_id

    @classmethod
    def from_config(cls, config) -> "GitLabClient":
        """
        Create a GitLabClient from a ProjectConfig object.

        Args:
            config: A ProjectConfig (or any object with .gitlab.url, .gitlab.private_token, .gitlab.project_id)
        """
        return cls(
            gitlab_url=config.gitlab.url,
            private_token=config.gitlab.private_token,
            default_project_id=config.gitlab.project_id,
        )

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------

    def _make_request(self, endpoint: str, params: dict = None,
                      project_id: int = None) -> dict | list:
        """Make a GET request to the GitLab API."""
        url = f"{self.gitlab_url}/api/v4/{endpoint}"
        if params:
            url += "?" + urllib.parse.urlencode(params)

        req = urllib.request.Request(url)
        req.add_header("PRIVATE-TOKEN", self.private_token)

        try:
            with urllib.request.urlopen(req) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise GitLabAPIError(e.code, error_body, url)

    def _make_mutating_request(self, endpoint: str, method: str = "POST",
                               data: dict = None) -> dict:
        """Make a POST/PUT/DELETE request to the GitLab API."""
        url = f"{self.gitlab_url}/api/v4/{endpoint}"
        body = json.dumps(data).encode("utf-8") if data else None

        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("PRIVATE-TOKEN", self.private_token)
        req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req) as response:
                if response.status == 204:
                    return {}
                return json.load(response)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise GitLabAPIError(e.code, error_body, url)

    def _pid(self, project_id: Optional[int] = None) -> int:
        """Resolve the project ID to use."""
        return project_id if project_id is not None else self.default_project_id

    # ------------------------------------------------------------------
    # Issues
    # ------------------------------------------------------------------

    def list_issues(self, search: str = None, labels: str = None,
                    state: str = "opened", per_page: int = 50,
                    project_id: int = None) -> list:
        """List issues, optionally filtered by search term and/or labels."""
        params = {"scope": "all", "state": state, "per_page": per_page}
        if search:
            params["search"] = search
        if labels:
            params["labels"] = labels

        endpoint = f"projects/{self._pid(project_id)}/issues"
        return self._make_request(endpoint, params)

    def get_issue(self, iid: int, project_id: int = None) -> dict:
        """Get a single issue by its internal ID."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}"
        return self._make_request(endpoint)

    def list_assigned_issues(self, state: str = "opened", per_page: int = 20,
                             project_id: int = None) -> list:
        """List issues assigned to the authenticated user."""
        params = {"state": state, "scope": "assigned_to_me", "per_page": per_page}
        endpoint = f"projects/{self._pid(project_id)}/issues"
        return self._make_request(endpoint, params)

    def create_issue(self, title: str, description: str = None,
                     milestone_id: int = None, assignee_id: int = None,
                     labels: str = None, project_id: int = None) -> dict:
        """Create a new issue."""
        data = {"title": title}
        if description:
            data["description"] = description
        if milestone_id:
            data["milestone_id"] = milestone_id
        if assignee_id:
            data["assignee_ids"] = [assignee_id]
        if labels:
            data["labels"] = labels

        endpoint = f"projects/{self._pid(project_id)}/issues"
        return self._make_mutating_request(endpoint, "POST", data)

    def update_issue(self, iid: int, data: dict, project_id: int = None) -> dict:
        """Update an issue with arbitrary data (title, description, labels, etc.)."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}"
        return self._make_mutating_request(endpoint, "PUT", data)

    def add_label(self, iid: int, label: str, project_id: int = None) -> dict:
        """Add a label to an issue (preserving existing labels)."""
        issue = self.get_issue(iid, project_id)
        labels = issue.get("labels", [])
        if label not in labels:
            labels.append(label)
        return self.update_issue(iid, {"labels": ",".join(labels)}, project_id)

    def remove_label(self, iid: int, label: str, project_id: int = None) -> dict:
        """Remove a label from an issue."""
        issue = self.get_issue(iid, project_id)
        labels = issue.get("labels", [])
        if label in labels:
            labels.remove(label)
        return self.update_issue(iid, {"labels": ",".join(labels)}, project_id)

    def assign_user(self, iid: int, username_query: str,
                    project_id: int = None) -> dict:
        """Assign a user to an issue by searching for their username."""
        users = self._make_request("users", {"search": username_query})
        if not users:
            raise ValueError(f"User '{username_query}' not found.")
        user_id = users[0]["id"]
        return self.update_issue(iid, {"assignee_ids": [user_id]}, project_id)

    def update_issue_description(self, iid: int, description: str,
                                 project_id: int = None) -> dict:
        """Update the description of an issue."""
        return self.update_issue(iid, {"description": description}, project_id)

    def update_issue_title(self, iid: int, title: str,
                           project_id: int = None) -> dict:
        """Update the title of an issue."""
        return self.update_issue(iid, {"title": title}, project_id)

    # ------------------------------------------------------------------
    # Issue Notes (Comments)
    # ------------------------------------------------------------------

    def comment_issue(self, iid: int, body: str, project_id: int = None) -> dict:
        """Add a comment to an issue."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}/notes"
        return self._make_mutating_request(endpoint, "POST", {"body": body})

    def comment_issue_from_file(self, iid: int, filepath: str,
                                project_id: int = None) -> dict:
        """Add a comment to an issue, reading content from a file."""
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        return self.comment_issue(iid, text, project_id)

    def edit_comment(self, iid: int, note_id: int, body: str,
                     project_id: int = None) -> dict:
        """Edit an existing comment."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}/notes/{note_id}"
        return self._make_mutating_request(endpoint, "PUT", {"body": body})

    def list_issue_notes(self, iid: int, per_page: int = 100,
                         project_id: int = None) -> list:
        """List all non-system notes for an issue."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}/notes"
        notes = self._make_request(endpoint, {"sort": "desc", "per_page": per_page})
        return [n for n in notes if not n.get("system", False)]

    def reply_discussion(self, iid: int, discussion_id: str, body: str,
                         project_id: int = None) -> dict:
        """Reply to a specific discussion thread."""
        endpoint = (f"projects/{self._pid(project_id)}/issues/{iid}"
                    f"/discussions/{discussion_id}/notes")
        return self._make_mutating_request(endpoint, "POST", {"body": body})

    # ------------------------------------------------------------------
    # Issue Links
    # ------------------------------------------------------------------

    def link_issues(self, source_iid: int, target_iid: int,
                    project_id: int = None) -> dict:
        """Link two issues within the same project."""
        pid = self._pid(project_id)
        endpoint = f"projects/{pid}/issues/{source_iid}/links"
        data = {"target_project_id": pid, "target_issue_iid": int(target_iid)}
        return self._make_mutating_request(endpoint, "POST", data)

    def link_issues_cross_project(self, source_project_id: int, source_iid: int,
                                  target_project_id: int,
                                  target_iid: int) -> dict:
        """Link issues across different projects."""
        endpoint = f"projects/{source_project_id}/issues/{source_iid}/links"
        data = {
            "target_project_id": target_project_id,
            "target_issue_iid": int(target_iid),
        }
        return self._make_mutating_request(endpoint, "POST", data)

    def get_issue_links(self, iid: int, project_id: int = None) -> list:
        """Get all linked issues."""
        endpoint = f"projects/{self._pid(project_id)}/issues/{iid}/links"
        return self._make_request(endpoint)

    # ------------------------------------------------------------------
    # Merge Requests
    # ------------------------------------------------------------------

    def create_merge_request(self, source_branch: str, target_branch: str,
                             title: str, description: str = None,
                             project_id: int = None) -> dict:
        """Create a merge request."""
        data = {
            "source_branch": source_branch,
            "target_branch": target_branch,
            "title": title,
            "remove_source_branch": True,
        }
        if description:
            data["description"] = description

        endpoint = f"projects/{self._pid(project_id)}/merge_requests"
        return self._make_mutating_request(endpoint, "POST", data)

    def update_merge_request(self, iid: int, state_event: str,
                             project_id: int = None) -> dict:
        """Update a merge request (close, reopen)."""
        endpoint = f"projects/{self._pid(project_id)}/merge_requests/{iid}"
        return self._make_mutating_request(endpoint, "PUT",
                                           {"state_event": state_event})

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def list_users(self, search: str) -> list:
        """Search for users by name/username."""
        return self._make_request("users", {"search": search})

    def get_user(self, user_id: int) -> dict:
        """Get full user details by ID."""
        return self._make_request(f"users/{user_id}")

    def list_user_issues(self, user_id: int, state: str = "all",
                         per_page: int = 50, project_id: int = None) -> list:
        """List issues created by a specific user."""
        params = {"author_id": user_id, "per_page": per_page, "state": state}
        endpoint = f"projects/{self._pid(project_id)}/issues"
        return self._make_request(endpoint, params)

    # ------------------------------------------------------------------
    # Milestones
    # ------------------------------------------------------------------

    def list_milestones(self, project_id: int = None) -> list:
        """List project milestones."""
        endpoint = f"projects/{self._pid(project_id)}/milestones"
        return self._make_request(endpoint)

    # ------------------------------------------------------------------
    # Projects
    # ------------------------------------------------------------------

    def list_projects(self, search: str = "") -> list:
        """Search for GitLab projects."""
        return self._make_request("projects",
                                  {"search": search, "simple": True})

    # ------------------------------------------------------------------
    # Wiki
    # ------------------------------------------------------------------

    def list_wiki(self, with_content: bool = False,
                  project_id: int = None) -> list:
        """List wiki pages."""
        endpoint = f"projects/{self._pid(project_id)}/wikis"
        return self._make_request(endpoint, {"with_content": with_content})

    def get_wiki(self, slug: str, project_id: int = None) -> dict:
        """Get a wiki page by slug."""
        safe_slug = urllib.parse.quote(slug, safe="/")
        endpoint = f"projects/{self._pid(project_id)}/wikis/{safe_slug}"
        return self._make_request(endpoint)

    def delete_wiki(self, slug: str, project_id: int = None) -> dict:
        """Delete a wiki page."""
        safe_slug = urllib.parse.quote(slug, safe="/")
        endpoint = f"projects/{self._pid(project_id)}/wikis/{safe_slug}"
        url = f"{self.gitlab_url}/api/v4/{endpoint}"

        req = urllib.request.Request(url, method="DELETE")
        req.add_header("PRIVATE-TOKEN", self.private_token)

        try:
            with urllib.request.urlopen(req) as response:
                return {"status": response.status}
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise GitLabAPIError(e.code, error_body, url)


class GitLabAPIError(Exception):
    """Raised when a GitLab API call fails."""

    def __init__(self, status_code: int, body: str, url: str):
        self.status_code = status_code
        self.body = body
        self.url = url
        super().__init__(f"GitLab API Error {status_code}: {body} (URL: {url})")


# ---------------------------------------------------------------------------
# CLI compatibility — allows running as: python3 -m core.gitlab_client <cmd>
# ---------------------------------------------------------------------------

def _cli_main():
    """CLI entry point for backward compatibility with query_gitlab.py usage."""
    import os as _os

    if len(sys.argv) < 2:
        print("Usage: python3 -m core.gitlab_client <command> [args...] [--project_id <id>]")
        print("Commands: list_issues, get_issue, list_assigned_issues, create_issue,")
        print("          update_issue, comment_issue, edit_comment, reply_discussion,")
        print("          create_merge_request, list_users, get_user, link_issues,")
        print("          list_wiki, get_wiki, delete_wiki, list_projects, etc.")
        print("\nCredentials are read from environment variables:")
        print("  GITLAB_URL, GITLAB_PRIVATE_TOKEN, GITLAB_PROJECT_ID")
        sys.exit(1)

    url = _os.environ.get("GITLAB_URL", "")
    token = _os.environ.get("GITLAB_PRIVATE_TOKEN", "")
    project_id = int(_os.environ.get("GITLAB_PROJECT_ID", "0"))

    if not url or not token:
        print("Error: GITLAB_URL and GITLAB_PRIVATE_TOKEN must be set.")
        sys.exit(1)

    args = sys.argv[2:]

    # Handle --project_id flag
    if "--project_id" in args:
        idx = args.index("--project_id")
        project_id = int(args[idx + 1])
        args.pop(idx + 1)
        args.pop(idx)

    client = GitLabClient(url, token, project_id)
    command = sys.argv[1]

    # Route commands (simplified — extend as needed)
    try:
        if command == "list_issues":
            search = args[0] if args else None
            issues = client.list_issues(search=search)
            print(f"Found {len(issues)} issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']} "
                      f"(Labels: {', '.join(issue['labels'])})")

        elif command == "get_issue":
            data = client.get_issue(int(args[0]))
            print(f"Title: {data['title']}")
            print(f"Description:\n{data['description']}")
            print(f"State: {data['state']}")
            print(f"Labels: {', '.join(data['labels'])}")
            print(f"Web URL: {data['web_url']}")

        elif command == "list_assigned_issues":
            issues = client.list_assigned_issues()
            print(f"Found {len(issues)} assigned issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']}")

        elif command == "create_issue":
            result = client.create_issue(
                title=args[0],
                description=args[1] if len(args) > 1 else None
            )
            print(f"Created Issue #{result['iid']}: {result['web_url']}")

        elif command == "comment_issue":
            result = client.comment_issue(int(args[0]), args[1])
            print(f"Comment added to #{args[0]} (Note ID: {result['id']})")

        elif command == "link_issues":
            client.link_issues(int(args[0]), int(args[1]))
            print(f"Linked #{args[0]} with #{args[1]}")

        elif command == "list_users":
            users = client.list_users(args[0])
            print(f"Found {len(users)} users:")
            for u in users:
                print(f"ID: {u['id']} - {u['username']} - {u['name']}")

        elif command == "list_projects":
            projects = client.list_projects(args[0] if args else "")
            for p in projects:
                print(f"ID: {p['id']} - {p['name']}")

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    except GitLabAPIError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    _cli_main()
