"""
Masri Engine — Git Utilities

Configuration-driven repository detection and git operations.
Replaces the hardcoded detect_repository.sh with a Python implementation
that reads repository paths from project configuration.
"""

import subprocess
import re
from pathlib import Path
from typing import Optional


class GitUtils:
    """
    Git utility class parameterized by project configuration.

    All repository paths, agent identity, and commit formats
    are read from the injected config — no hardcoded values.
    """

    def __init__(self, config):
        """
        Initialize GitUtils from a ProjectConfig.

        Args:
            config: A ProjectConfig object.
        """
        self.config = config
        self.agent_name = config.agent.name
        self.agent_email = config.agent.email
        self.commit_format = config.git.commit_format
        self.branch_format = config.git.branch_format
        self.repositories = config.git.repositories

    # ------------------------------------------------------------------
    # Repository detection
    # ------------------------------------------------------------------

    def get_repo_root(self, cwd: str = None) -> Optional[str]:
        """
        Get the git repository root for the given working directory.

        Args:
            cwd: Working directory to check. Defaults to current dir.

        Returns:
            Absolute path to the repo root, or None if not in a repo.
        """
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                capture_output=True, text=True, cwd=cwd
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except FileNotFoundError:
            pass
        return None

    def detect_repository(self, cwd: str = None) -> dict:
        """
        Detect which repository standard set applies for the given directory.

        Returns a dict with:
        - repository: Name/type of the detected repository
        - standard: Which standard file/skill applies
        - commit_format: The commit message format to use
        - author: The git author string to use

        Args:
            cwd: Working directory. Defaults to current dir.
        """
        repo_root = self.get_repo_root(cwd)

        if repo_root is None:
            return {
                "repository": "NONE",
                "standard": "Not in a git repository",
                "commit_format": "",
                "author": f"{self.agent_name} <{self.agent_email}>",
            }

        # Check if repo root matches any configured repository
        for repo_path in self.repositories:
            # Normalize for comparison
            normalized_root = Path(repo_root).resolve()
            normalized_repo = Path(repo_path).resolve()

            # Exact match or subdirectory match
            if normalized_root == normalized_repo or \
               str(normalized_root).startswith(str(normalized_repo)):
                return {
                    "repository": self.config.project_name,
                    "standard": f"Project git standards ({self.commit_format})",
                    "commit_format": self._get_format_string(),
                    "author": f"{self.agent_name} <{self.agent_email}>",
                }

        # Default: general standards
        return {
            "repository": "Other",
            "standard": "Default conventional commits",
            "commit_format": "type(scope): subject",
            "author": f"{self.agent_name} <{self.agent_email}>",
        }

    # ------------------------------------------------------------------
    # Commit & Branch formatting
    # ------------------------------------------------------------------

    def format_commit_message(self, ticket_id: Optional[int], commit_type: str,
                              scope: str, subject: str,
                              body: str = None) -> str:
        """
        Format a commit message according to the project's standards.

        Args:
            ticket_id: Issue/ticket ID (optional for conventional format)
            commit_type: feat, fix, docs, etc.
            scope: Component scope (optional)
            subject: Short description
            body: Extended description (optional)
        """
        scope_str = f"({scope})" if scope else ""

        if self.commit_format == "ticket-conventional" and ticket_id:
            message = f"(#{ticket_id}) {commit_type}{scope_str}: {subject}"
        else:
            message = f"{commit_type}{scope_str}: {subject}"

        if body:
            message += f"\n\n{body}"

        return message

    def format_branch_name(self, ticket_id: int, title: str,
                           branch_type: str = "feature") -> str:
        """
        Format a branch name according to the project's standards.

        Args:
            ticket_id: Issue/ticket ID
            title: Branch title (will be kebab-cased)
            branch_type: feature, bugfix, hotfix
        """
        title_kebab = self._to_kebab_case(title)
        branch = self.branch_format.replace("{ticket_id}", str(ticket_id))
        branch = branch.replace("{title_kebab}", title_kebab)
        branch = branch.replace("{type}", branch_type)

        # If branch_format doesn't include the type prefix, prepend it
        if not branch.startswith(branch_type):
            branch = f"{branch_type}/{branch}"

        return branch

    def get_author_flag(self) -> str:
        """Get the --author flag value for git commit commands."""
        return f'{self.agent_name} <{self.agent_email}>'

    def get_commit_command(self, message: str) -> str:
        """
        Build a complete git commit command string.

        Args:
            message: The commit message.
        """
        author = self.get_author_flag()
        # Escape double quotes in message
        safe_message = message.replace('"', '\\"')
        return f'git commit -m "{safe_message}" --author="{author}"'

    # ------------------------------------------------------------------
    # Git info queries
    # ------------------------------------------------------------------

    def get_current_branch(self, cwd: str = None) -> Optional[str]:
        """Get the current git branch name."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True, text=True, cwd=cwd
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except FileNotFoundError:
            pass
        return None

    def get_git_user(self, cwd: str = None) -> dict:
        """Get the configured git user name and email."""
        name = email = ""
        try:
            result = subprocess.run(
                ["git", "config", "user.name"],
                capture_output=True, text=True, cwd=cwd
            )
            if result.returncode == 0:
                name = result.stdout.strip()

            result = subprocess.run(
                ["git", "config", "user.email"],
                capture_output=True, text=True, cwd=cwd
            )
            if result.returncode == 0:
                email = result.stdout.strip()
        except FileNotFoundError:
            pass

        return {"name": name, "email": email}

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_format_string(self) -> str:
        """Get a human-readable commit format string."""
        if self.commit_format == "ticket-conventional":
            return "(#<TicketID>) type(scope): subject"
        return "type(scope): subject"

    @staticmethod
    def _to_kebab_case(text: str) -> str:
        """Convert text to kebab-case."""
        # Replace non-alphanumeric with hyphens
        text = re.sub(r'[^a-zA-Z0-9]+', '-', text)
        # Lowercase
        text = text.lower().strip('-')
        # Collapse multiple hyphens
        text = re.sub(r'-+', '-', text)
        return text
