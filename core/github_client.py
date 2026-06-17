"""
Masri Engine — GitHub API Client

A configuration-driven GitHub API client. All credentials and repository
identifiers are injected via ProjectConfig — zero hardcoded values.

Mimics the GitLabClient public API for plug-and-play platform switching.
"""

import json
import urllib.request
import urllib.parse
import sys
import re
from typing import Optional, Union


class GitHubClient:
    """
    GitHub API client that operates against a specific GitHub repository,
    as defined by a ProjectConfig's github settings.
    """

    def __init__(self, github_url: str, private_token: str, owner: str, repo: str, additional_projects: dict = None):
        """
        Initialize the GitHub client.

        Args:
            github_url: Base URL of the GitHub API (e.g. https://api.github.com)
            private_token: GitHub Personal Access Token
            owner: Repository owner (user or organization)
            repo: Repository name
            additional_projects: Dict mapping aliases to repository strings (e.g. {"framework": "owner/repo"})
        """
        self.github_url = github_url.rstrip("/")
        self.private_token = private_token
        self.owner = owner
        self.repo = repo
        self.additional_projects = additional_projects or {}

    @classmethod
    def from_config(cls, config) -> "GitHubClient":
        """
        Create a GitHubClient from a ProjectConfig object.

        Args:
            config: A ProjectConfig (or any object with .github.url, .github.private_token, .github.owner, .github.repo)
        """
        return cls(
            github_url=config.github.url,
            private_token=config.github.private_token,
            owner=config.github.owner,
            repo=config.github.repo,
            additional_projects=getattr(config.github, "additional_projects", {})
        )

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------

    def _make_request(self, endpoint: str, params: dict = None) -> Union[dict, list]:
        """Make a GET request to the GitHub API."""
        # Check if the endpoint is already a full URL
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            url = endpoint
        else:
            url = f"{self.github_url}/{endpoint}"

        if params:
            url += "?" + urllib.parse.urlencode(params)

        req = urllib.request.Request(url)
        req.add_header("Authorization", f"token {self.private_token}")
        req.add_header("Accept", "application/vnd.github.v3+json")
        req.add_header("User-Agent", "Masri-Engine-Agent")

        try:
            with urllib.request.urlopen(req) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise GitHubAPIError(e.code, error_body, url)

    def _make_mutating_request(self, endpoint: str, method: str = "POST",
                               data: dict = None) -> dict:
        """Make a POST/PUT/PATCH/DELETE request to the GitHub API."""
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            url = endpoint
        else:
            url = f"{self.github_url}/{endpoint}"

        body = json.dumps(data).encode("utf-8") if data is not None else None

        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Authorization", f"token {self.private_token}")
        req.add_header("Accept", "application/vnd.github.v3+json")
        req.add_header("User-Agent", "Masri-Engine-Agent")
        if body:
            req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req) as response:
                if response.status in (201, 204):
                    # Check if response has body (e.g. 204 has no body, 201 has body)
                    try:
                        content = response.read()
                        if not content:
                            return {}
                        return json.loads(content.decode("utf-8"))
                    except Exception:
                        return {}
                return json.load(response)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise GitHubAPIError(e.code, error_body, url)

    def _resolve_repo(self, project_id: Optional[Union[str, int]] = None) -> tuple[str, str]:
        """
        Resolve the repository owner and name from the project_id parameter.
        Supports: "owner/repo", numeric aliases/keys mapped in additional_projects, or default repo.
        """
        if project_id is not None:
            pid_str = str(project_id)
            if "/" in pid_str:
                parts = pid_str.split("/", 1)
                return parts[0], parts[1]
            if pid_str in self.additional_projects:
                repo_str = self.additional_projects[pid_str]
                if "/" in repo_str:
                    parts = repo_str.split("/", 1)
                    return parts[0], parts[1]
        return self.owner, self.repo

    # ------------------------------------------------------------------
    # Data Transformers
    # ------------------------------------------------------------------

    def _transform_issue(self, item: dict) -> dict:
        """Transform a GitHub Issue or Pull Request object to look like GitLab's."""
        if not item:
            return {}

        state = item.get("state", "open")
        if state == "open":
            state = "opened"

        user = item.get("user") or {}
        author = {
            "name": user.get("login", "unknown"),
            "username": user.get("login", "unknown"),
            "id": user.get("id", 0)
        }

        labels = item.get("labels", [])
        if labels and isinstance(labels[0], dict):
            labels = [l["name"] for l in labels]

        # Alias/Map key fields
        return {
            "iid": item.get("number"),
            "id": item.get("id"),
            "number": item.get("number"),
            "title": item.get("title", ""),
            "description": item.get("body", "") or "",
            "body": item.get("body", "") or "",
            "state": state,
            "labels": labels,
            "web_url": item.get("html_url", ""),
            "html_url": item.get("html_url", ""),
            "author": author,
            "assignee": item.get("assignee", {}).get("login") if item.get("assignee") else None,
            "assignees": [a.get("login") for a in item.get("assignees", [])] if item.get("assignees") else [],
        }

    def _transform_note(self, item: dict) -> dict:
        """Transform a GitHub Comment object to look like a GitLab Note."""
        user = item.get("user") or {}
        return {
            "id": item.get("id"),
            "body": item.get("body", ""),
            "author": {
                "name": user.get("login", "unknown"),
                "username": user.get("login", "unknown"),
            },
            "system": False
        }

    def _get_authenticated_username(self) -> str:
        """Fetch and cache the username of the token holder."""
        if not hasattr(self, "_auth_username"):
            try:
                user_data = self._make_request("user")
                self._auth_username = user_data.get("login", "")
            except Exception:
                self._auth_username = ""
        return self._auth_username

    # ------------------------------------------------------------------
    # Issues
    # ------------------------------------------------------------------

    def list_issues(self, search: str = None, labels: str = None,
                    state: str = "opened", per_page: int = 50,
                    project_id: Optional[Union[str, int]] = None) -> list:
        """List issues, optionally filtered by search term and/or labels."""
        owner, repo = self._resolve_repo(project_id)
        gh_state = "open" if state == "opened" else state

        if search:
            q = f"{search} repo:{owner}/{repo} is:issue"
            if gh_state != "all":
                q += f" state:{gh_state}"
            if labels:
                for label in labels.split(","):
                    q += f' label:"{label.strip()}"'
            res = self._make_request("search/issues", {"q": q, "per_page": per_page})
            return [self._transform_issue(i) for i in res.get("items", [])]

        params = {"state": gh_state, "per_page": per_page}
        if labels:
            params["labels"] = labels

        endpoint = f"repos/{owner}/{repo}/issues"
        raw_items = self._make_request(endpoint, params)
        # Exclude Pull Requests (GitHub api returns PRs in /issues endpoint)
        return [self._transform_issue(i) for i in raw_items if "pull_request" not in i]

    def get_issue(self, iid: int, project_id: Optional[Union[str, int]] = None) -> dict:
        """Get a single issue by its number."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}"
        return self._transform_issue(self._make_request(endpoint))

    def list_assigned_issues(self, state: str = "opened", per_page: int = 20,
                             project_id: Optional[Union[str, int]] = None) -> list:
        """List issues assigned to the authenticated user."""
        owner, repo = self._resolve_repo(project_id)
        gh_state = "open" if state == "opened" else state
        username = self._get_authenticated_username()

        params = {"state": gh_state, "per_page": per_page}
        if username:
            params["assignee"] = username

        endpoint = f"repos/{owner}/{repo}/issues"
        raw_items = self._make_request(endpoint, params)
        return [self._transform_issue(i) for i in raw_items if "pull_request" not in i]

    def create_issue(self, title: str, description: str = None,
                      milestone_id: int = None, assignee_id: Union[str, int] = None,
                      labels: Union[str, list] = None, project_id: Optional[Union[str, int]] = None) -> dict:
        """Create a new issue."""
        owner, repo = self._resolve_repo(project_id)
        data = {"title": title}
        if description:
            data["body"] = description
        if milestone_id:
            data["milestone"] = int(milestone_id)
        if assignee_id:
            try:
                if isinstance(assignee_id, str) and not assignee_id.isdigit():
                    data["assignees"] = [assignee_id]
                else:
                    u = self.get_user(int(assignee_id))
                    if u and "username" in u:
                        data["assignees"] = [u["username"]]
            except Exception:
                pass
        if labels:
            if isinstance(labels, str):
                data["labels"] = [l.strip() for l in labels.split(",") if l.strip()]
            else:
                data["labels"] = labels

        endpoint = f"repos/{owner}/{repo}/issues"
        result = self._make_mutating_request(endpoint, "POST", data)
        return self._transform_issue(result)

    def update_issue(self, iid: int, data: dict, project_id: Optional[Union[str, int]] = None) -> dict:
        """Update an issue with arbitrary data (title, body, labels, state, etc.)."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}"

        # Map GitLab properties to GitHub equivalents
        gh_data = {}
        if "title" in data:
            gh_data["title"] = data["title"]
        if "description" in data:
            gh_data["body"] = data["description"]
        if "body" in data:
            gh_data["body"] = data["body"]
        if "state_event" in data:
            event = data["state_event"]
            if event == "close":
                gh_data["state"] = "closed"
            elif event == "reopen":
                gh_data["state"] = "open"
        if "state" in data:
            val = data["state"]
            gh_data["state"] = "open" if val == "opened" else val
        if "labels" in data:
            labels = data["labels"]
            if isinstance(labels, str):
                gh_data["labels"] = [l.strip() for l in labels.split(",") if l.strip()]
            else:
                gh_data["labels"] = labels
        if "assignee_ids" in data:
            ids = data["assignee_ids"]
            if not ids:
                gh_data["assignees"] = []
            else:
                assignees = []
                for aid in ids:
                    try:
                        if isinstance(aid, str) and not aid.isdigit():
                            assignees.append(aid)
                        else:
                            u = self.get_user(int(aid))
                            if u and "username" in u:
                                assignees.append(u["username"])
                    except Exception:
                        pass
                gh_data["assignees"] = assignees

        result = self._make_mutating_request(endpoint, "PATCH", gh_data)
        return self._transform_issue(result)

    def add_label(self, iid: int, label: str, project_id: Optional[Union[str, int]] = None) -> dict:
        """Add a label to an issue (preserving existing labels)."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}/labels"
        self._make_mutating_request(endpoint, "POST", {"labels": [label]})
        return self.get_issue(iid, project_id)

    def remove_label(self, iid: int, label: str, project_id: Optional[Union[str, int]] = None) -> dict:
        """Remove a label from an issue."""
        owner, repo = self._resolve_repo(project_id)
        safe_label = urllib.parse.quote(label)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}/labels/{safe_label}"
        try:
            self._make_mutating_request(endpoint, "DELETE")
        except Exception:
            pass
        return self.get_issue(iid, project_id)

    def assign_user(self, iid: int, username_query: str,
                    project_id: Optional[Union[str, int]] = None) -> dict:
        """Assign a user to an issue by username query."""
        owner, repo = self._resolve_repo(project_id)
        users = self.list_users(username_query)
        username = users[0]["username"] if users else username_query

        endpoint = f"repos/{owner}/{repo}/issues/{iid}/assignees"
        self._make_mutating_request(endpoint, "POST", {"assignees": [username]})
        return self.get_issue(iid, project_id)

    def update_issue_description(self, iid: int, description: str,
                                 project_id: Optional[Union[str, int]] = None) -> dict:
        """Update the description (body) of an issue."""
        return self.update_issue(iid, {"description": description}, project_id)

    def update_issue_title(self, iid: int, title: str,
                           project_id: Optional[Union[str, int]] = None) -> dict:
        """Update the title of an issue."""
        return self.update_issue(iid, {"title": title}, project_id)

    # ------------------------------------------------------------------
    # Issue Notes (Comments)
    # ------------------------------------------------------------------

    def comment_issue(self, iid: int, body: str, project_id: Optional[Union[str, int]] = None) -> dict:
        """Add a comment to an issue."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}/comments"
        res = self._make_mutating_request(endpoint, "POST", {"body": body})
        return self._transform_note(res)

    def comment_issue_from_file(self, iid: int, filepath: str,
                                project_id: Optional[Union[str, int]] = None) -> dict:
        """Add a comment to an issue, reading content from a file."""
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        return self.comment_issue(iid, text, project_id)

    def edit_comment(self, iid: int, note_id: int, body: str,
                     project_id: Optional[Union[str, int]] = None) -> dict:
        """Edit an existing comment."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/comments/{note_id}"
        res = self._make_mutating_request(endpoint, "PATCH", {"body": body})
        return self._transform_note(res)

    def list_issue_notes(self, iid: int, per_page: int = 100,
                         project_id: Optional[Union[str, int]] = None) -> list:
        """List all comments for an issue."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/issues/{iid}/comments"
        comments = self._make_request(endpoint, {"per_page": per_page})
        return [self._transform_note(c) for c in comments]

    def reply_discussion(self, iid: int, discussion_id: str, body: str,
                         project_id: Optional[Union[str, int]] = None) -> dict:
        """Reply to a discussion by posting a general issue comment."""
        # Simulated discussion reply for GitHub
        reply_body = f"_[Reply to thread {discussion_id}]_\n\n{body}"
        return self.comment_issue(iid, reply_body, project_id)

    # ------------------------------------------------------------------
    # Issue Links (Simulated)
    # ------------------------------------------------------------------

    def link_issues(self, source_iid: int, target_iid: int,
                    project_id: Optional[Union[str, int]] = None) -> dict:
        """Link two issues by commenting a cross-reference link."""
        owner, repo = self._resolve_repo(project_id)
        # GitHub automatically links issues when commented as "#<number>" or "owner/repo#number"
        comment_text = f"Linked to #{target_iid}"
        return self.comment_issue(source_iid, comment_text, project_id)

    def link_issues_cross_project(self, source_project_id: Union[str, int], source_iid: int,
                                  target_project_id: Union[str, int],
                                  target_iid: int) -> dict:
        """Link issues across different repositories."""
        source_owner, source_repo = self._resolve_repo(source_project_id)
        target_owner, target_repo = self._resolve_repo(target_project_id)
        
        target_ref = f"{target_owner}/{target_repo}#{target_iid}"
        comment_text = f"Linked to {target_ref}"
        
        # Post the comment on the source issue
        endpoint = f"repos/{source_owner}/{source_repo}/issues/{source_iid}/comments"
        res = self._make_mutating_request(endpoint, "POST", {"body": comment_text})
        return self._transform_note(res)

    def get_issue_links(self, iid: int, project_id: Optional[Union[str, int]] = None) -> list:
        """Parse the issue body and comments to find simulated references."""
        owner, repo = self._resolve_repo(project_id)
        issue = self.get_issue(iid, project_id)
        
        text = issue.get("description", "")
        try:
            notes = self.list_issue_notes(iid, project_id=project_id)
            for note in notes:
                text += "\n" + note.get("body", "")
        except Exception:
            pass

        # Scan for Linked to #number or Linked to owner/repo#number
        import re
        # Match pattern like: Linked to (#123) or Linked to (owner/repo#123) or just Linked to #123
        pattern = r"(?:[Ll]inked to\s+)?(?:([\w-]+/[\w-]+))?#(\d+)"
        matches = re.findall(pattern, text)
        
        links = []
        seen = set()
        for ref_repo, num_str in matches:
            num = int(num_str)
            if num == iid:
                continue
            if num not in seen:
                seen.add(num)
                # Build mock issue link object
                links.append({
                    "iid": num,
                    "title": f"Linked Issue #{num}",
                    "state": "opened",
                    "link_type": "related"
                })
        return links

    # ------------------------------------------------------------------
    # Merge Requests (Pull Requests)
    # ------------------------------------------------------------------

    def create_merge_request(self, source_branch: str, target_branch: str,
                             title: str, description: str = None,
                             project_id: Optional[Union[str, int]] = None) -> dict:
        """Create a Pull Request on GitHub."""
        owner, repo = self._resolve_repo(project_id)
        data = {
            "title": title,
            "head": source_branch,
            "base": target_branch,
        }
        if description:
            data["body"] = description

        endpoint = f"repos/{owner}/{repo}/pulls"
        res = self._make_mutating_request(endpoint, "POST", data)
        
        return {
            "iid": res.get("number"),
            "id": res.get("id"),
            "number": res.get("number"),
            "title": res.get("title"),
            "description": res.get("body", ""),
            "source_branch": source_branch,
            "target_branch": target_branch,
            "web_url": res.get("html_url"),
            "html_url": res.get("html_url"),
        }

    def update_merge_request(self, iid: int, state_event: str,
                             project_id: Optional[Union[str, int]] = None) -> dict:
        """Update Pull Request state (open/close)."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/pulls/{iid}"
        
        state = "closed" if state_event == "close" else "open"
        res = self._make_mutating_request(endpoint, "PATCH", {"state": state})
        
        return {
            "iid": res.get("number"),
            "id": res.get("id"),
            "number": res.get("number"),
            "title": res.get("title"),
            "description": res.get("body", ""),
            "web_url": res.get("html_url"),
        }

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def list_users(self, search: str) -> list:
        """Search for users by username/login."""
        res = self._make_request("search/users", {"q": search})
        users = []
        for u in res.get("items", []):
            users.append({
                "id": u.get("id"),
                "username": u.get("login"),
                "name": u.get("login")
            })
        return users

    def get_user(self, user_id: int) -> dict:
        """Get full user details by numeric ID."""
        res = self._make_request(f"user/{user_id}")
        return {
            "id": res.get("id"),
            "username": res.get("login"),
            "name": res.get("name") or res.get("login")
        }

    def list_user_issues(self, user_id: int, state: str = "all",
                          per_page: int = 50, project_id: Optional[Union[str, int]] = None) -> list:
        """List issues created by a specific user."""
        username = ""
        try:
            u = self.get_user(user_id)
            username = u.get("username", "")
        except Exception:
            pass

        owner, repo = self._resolve_repo(project_id)
        gh_state = "open" if state == "opened" else state
        params = {"state": gh_state, "per_page": per_page}
        if username:
            params["creator"] = username

        endpoint = f"repos/{owner}/{repo}/issues"
        res = self._make_request(endpoint, params)
        return [self._transform_issue(i) for i in res if "pull_request" not in i]

    # ------------------------------------------------------------------
    # Milestones
    # ------------------------------------------------------------------

    def list_milestones(self, project_id: Optional[Union[str, int]] = None) -> list:
        """List repository milestones."""
        owner, repo = self._resolve_repo(project_id)
        endpoint = f"repos/{owner}/{repo}/milestones"
        res = self._make_request(endpoint)
        milestones = []
        for m in res:
            milestones.append({
                "id": m.get("id"),
                "iid": m.get("number"),
                "title": m.get("title"),
                "description": m.get("description", ""),
                "state": m.get("state")
            })
        return milestones

    # ------------------------------------------------------------------
    # Repositories (Projects)
    # ------------------------------------------------------------------

    def list_projects(self, search: str = "") -> list:
        """Search repositories or list user repositories."""
        if search:
            res = self._make_request("search/repositories", {"q": search})
            items = res.get("items", [])
        else:
            items = self._make_request("user/repos", {"per_page": 50})
        
        projects = []
        for p in items:
            projects.append({
                "id": p.get("id"),
                "name": p.get("name"),
                "path_with_namespace": p.get("full_name")
            })
        return projects

    # ------------------------------------------------------------------
    # Wiki (Not supported via REST API in GitHub)
    # ------------------------------------------------------------------

    def list_wiki(self, with_content: bool = False,
                  project_id: Optional[Union[str, int]] = None) -> list:
        """GitHub Wikis do not have REST API endpoints. Returns empty list."""
        return []

    def get_wiki(self, slug: str, project_id: Optional[Union[str, int]] = None) -> dict:
        """Wiki retrieval is not supported by GitHub REST API."""
        raise NotImplementedError("GitHub does not support a REST API for wikis.")

    def delete_wiki(self, slug: str, project_id: Optional[Union[str, int]] = None) -> dict:
        """Wiki deletion is not supported by GitHub REST API."""
        raise NotImplementedError("GitHub does not support a REST API for wikis.")


class GitHubAPIError(Exception):
    """Raised when a GitHub API call fails."""

    def __init__(self, status_code: int, body: str, url: str):
        self.status_code = status_code
        self.body = body
        self.url = url
        super().__init__(f"GitHub API Error {status_code}: {body} (URL: {url})")


def _cli_main():
    """CLI entry point for querying GitHub repositories."""
    import os as _os

    if len(sys.argv) < 2:
        print("Usage: python3 -m core.github_client <command> [args...] [--project_id <id>]")
        print("Commands: list_issues, get_issue, list_assigned_issues, create_issue,")
        print("          update_issue, comment_issue, edit_comment, reply_discussion,")
        print("          create_merge_request, list_users, get_user, link_issues,")
        print("          list_wiki, get_wiki, delete_wiki, list_projects, etc.")
        print("\nCredentials are read from environment variables:")
        print("  GITHUB_API_URL, GITHUB_TOKEN, GITHUB_OWNER, GITHUB_REPO")
        sys.exit(1)

    url = _os.environ.get("GITHUB_API_URL", "https://api.github.com")
    token = _os.environ.get("GITHUB_TOKEN", "") or _os.environ.get("GITHUB_PAT", "")
    owner = _os.environ.get("GITHUB_OWNER", "")
    repo = _os.environ.get("GITHUB_REPO", "")

    if not token or not owner or not repo:
        print("Error: GITHUB_TOKEN, GITHUB_OWNER, and GITHUB_REPO must be set.")
        sys.exit(1)

    args = sys.argv[2:]

    # Handle optional --project_id flag
    project_id = None
    if "--project_id" in args:
        idx = args.index("--project_id")
        project_id = args[idx + 1]
        args.pop(idx + 1)
        args.pop(idx)

    client = GitHubClient(url, token, owner, repo)
    command = sys.argv[1]

    try:
        if command == "list_issues":
            search = args[0] if args else None
            issues = client.list_issues(search=search, project_id=project_id)
            print(f"Found {len(issues)} issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']} "
                      f"(Labels: {', '.join(issue['labels'])})")

        elif command == "get_issue":
            data = client.get_issue(int(args[0]), project_id=project_id)
            print(f"Title: {data['title']}")
            print(f"Description:\n{data['description']}")
            print(f"State: {data['state']}")
            print(f"Labels: {', '.join(data['labels'])}")
            print(f"Web URL: {data['web_url']}")

        elif command == "list_assigned_issues":
            issues = client.list_assigned_issues(project_id=project_id)
            print(f"Found {len(issues)} assigned issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']}")

        elif command == "create_issue":
            result = client.create_issue(
                title=args[0],
                description=args[1] if len(args) > 1 else None,
                project_id=project_id
            )
            print(f"Created Issue #{result['iid']}: {result['web_url']}")

        elif command == "comment_issue":
            result = client.comment_issue(int(args[0]), args[1], project_id=project_id)
            print(f"Comment added to #{args[0]} (Comment ID: {result['id']})")

        elif command == "link_issues":
            client.link_issues(int(args[0]), int(args[1]), project_id=project_id)
            print(f"Linked #{args[0]} with #{args[1]}")

        elif command == "list_users":
            users = client.list_users(args[0])
            print(f"Found {len(users)} users:")
            for u in users:
                print(f"ID: {u['id']} - {u['username']} - {u['name']}")

        elif command == "list_projects":
            projects = client.list_projects(args[0] if args else "")
            for p in projects:
                print(f"ID: {p['id']} - {p['name']} - Path: {p['path_with_namespace']}")

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    except GitHubAPIError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    _cli_main()
