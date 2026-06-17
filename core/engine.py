"""
Masri Engine — Main Agent Engine

The core agent engine parameterized entirely by ProjectConfig.
Initializes, loads context, and processes tasks without any
hardcoded project references.

This module is the heart of the engine — it orchestrates all
other core modules based on the injected configuration.
"""

import os
from pathlib import Path
from typing import Optional

from .config_loader import ProjectConfig
from .gitlab_client import GitLabClient
from .github_client import GitHubClient
from .ai_client import AIClient
from .git_utils import GitUtils
from .logger import EngineLogger, create_logger
from .ticket_auditor import TicketAuditor


class AgentEngine:
    """
    Generic AI agent engine that initializes itself entirely
    from an injected ProjectConfig.

    Zero hardcoded project references — all behavior is
    determined by configuration.
    """

    def __init__(self, config: ProjectConfig, logger: EngineLogger = None):
        """
        Initialize the agent engine for a specific project.

        Args:
            config: A fully-resolved ProjectConfig object.
            logger: Optional logger. Created automatically if not provided.
        """
        self.config = config
        self.logger = logger or create_logger(config)

        # Initialize sub-modules
        if config.platform == "github":
            self.gitlab = GitHubClient.from_config(config)
        else:
            self.gitlab = GitLabClient.from_config(config)
            
        self.platform_client = self.gitlab
        self.ai = AIClient.from_config(config)
        self.git = GitUtils(config)
        self.auditor = TicketAuditor(self.gitlab, config, self.logger)

        # Runtime state
        self._context_loaded = False
        self._status = {}
        self._user_profile = None

        self.logger.info(
            f"Engine initialized for project: {config.project_name}",
            project_slug=config.project_slug,
            gitlab_project_id=config.gitlab.project_id if config.gitlab else None,
            github_repo=f"{config.github.owner}/{config.github.repo}" if config.github else None
        )

    # ------------------------------------------------------------------
    # Context loading
    # ------------------------------------------------------------------

    def load_context(self) -> dict:
        """
        Load the project context files (STATUS.md, context.md, etc.).

        Returns:
            Dict with loaded context data.
        """
        context = {
            "status": self._read_file_safe(self.config.get_status_path()),
            "context": self._read_file_safe(self.config.get_context_path()),
            "lessons_learned": self._read_file_safe(
                self.config.get_lessons_learned_path()
            ),
            "persona": self._read_file_safe(self.config.get_persona_path()),
        }

        self._status = context
        self._context_loaded = True

        self.logger.info("Project context loaded",
                         files_loaded=len([v for v in context.values() if v]))
        return context

    def identify_user(self, cwd: str = None) -> dict:
        """
        Identify the current user from git config and load their profile.

        Args:
            cwd: Working directory for git config lookup.

        Returns:
            User profile dict or empty dict if no profile found.
        """
        git_user = self.git.get_git_user(cwd)
        username = git_user.get("name", "").lower().replace(" ", "")

        if not username:
            self.logger.warning("Could not identify git user")
            return {}

        # Look for a matching profile in knowledge/users/
        users_dir = os.path.join(self.config.get_knowledge_dir(), "users")
        if not os.path.isdir(users_dir):
            return {"git": git_user, "profile": None}

        for filename in os.listdir(users_dir):
            if filename.endswith(".md"):
                name_part = filename[:-3].lower()
                if name_part in username or username in name_part:
                    profile_path = os.path.join(users_dir, filename)
                    profile_content = self._read_file_safe(profile_path)
                    self._user_profile = {
                        "git": git_user,
                        "profile_path": profile_path,
                        "profile": profile_content,
                    }
                    self.logger.info(f"User profile loaded: {filename}")
                    return self._user_profile

        return {"git": git_user, "profile": None}

    def run_onboarding(self, cwd: str = None) -> dict:
        """
        Execute the full onboarding sequence for a session.

        1. Load project context
        2. Identify user
        3. Load rules index
        4. Load workflows index
        5. Load knowledge index
        6. Scan configured directories

        Returns:
            Complete onboarding report dict.
        """
        report = {}

        # 1. Context
        report["context"] = self.load_context()

        # 2. User
        report["user"] = self.identify_user(cwd)

        # 3. Rules index
        report["rules"] = self._index_directory(self.config.get_rules_dir())

        # 4. Workflows index
        report["workflows"] = self._index_directory(
            self.config.get_workflows_dir()
        )

        # 5. Knowledge index
        report["knowledge"] = self._index_directory(
            self.config.get_knowledge_dir()
        )

        # 6. Scan configured directories
        scan_results = {}
        for scan_dir in self.config.paths.scan_directories:
            if os.path.isdir(scan_dir):
                scan_results[scan_dir] = self._index_directory(scan_dir)
        report["scanned_directories"] = scan_results

        self.logger.info("Onboarding complete",
                         rules_count=len(report["rules"]),
                         workflows_count=len(report["workflows"]),
                         knowledge_count=len(report["knowledge"]))

        return report

    # ------------------------------------------------------------------
    # Task processing
    # ------------------------------------------------------------------

    def check_assigned_issues(self) -> list:
        """
        Check for issues assigned to the agent on GitLab.

        Returns:
            List of assigned issue dicts.
        """
        try:
            issues = self.gitlab.list_assigned_issues()
            self.logger.info(f"Found {len(issues)} assigned issues")
            return issues
        except Exception as e:
            self.logger.error(f"Failed to fetch assigned issues: {e}")
            return []

    def process_issue(self, issue: dict) -> dict:
        """
        Process a single GitLab issue through the task pipeline.

        This is the generic pipeline — project-specific behavior is
        driven by the config (labels, reviewers, branch format, etc.).

        Args:
            issue: GitLab issue dict (from list_assigned_issues).

        Returns:
            Processing result dict.
        """
        iid = issue["iid"]
        title = issue["title"]

        self.logger.log_task_start(str(iid), "issue_processing",
                                   title=title)

        result = {
            "iid": iid,
            "title": title,
            "status": "pending",
            "actions": [],
        }

        try:
            # 1. Get full issue details
            details = self.gitlab.get_issue(iid)
            result["description"] = details.get("description", "")

            # 2. Set status to "Doing"
            doing_label = self.config.labels.doing
            self.gitlab.add_label(iid, doing_label)
            result["actions"].append(f"Added label: {doing_label}")

            # 3. Detect repository context
            repo_info = self.git.detect_repository()
            result["repository"] = repo_info

            # 4. Generate branch name
            branch_name = self.git.format_branch_name(iid, title)
            result["suggested_branch"] = branch_name

            result["status"] = "ready_for_implementation"
            self.logger.info(f"Issue #{iid} prepared for implementation",
                             branch=branch_name)

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            self.logger.log_task_error(str(iid), "issue_processing", str(e))

        return result

    def run_ticket_audit(self) -> str:
        """
        Run a ticket audit and return the formatted report.
        """
        result = self.auditor.audit()
        return self.auditor.format_report(result)

    # ------------------------------------------------------------------
    # Status management
    # ------------------------------------------------------------------

    def update_status(self, content: str) -> bool:
        """
        Write content to the project's STATUS.md.

        Args:
            content: Full STATUS.md content to write.

        Returns:
            True if successful.
        """
        status_path = self.config.get_status_path()
        try:
            with open(status_path, "w", encoding="utf-8") as f:
                f.write(content)
            self.logger.debug(f"STATUS.md updated")
            return True
        except Exception as e:
            self.logger.error(f"Failed to update STATUS.md: {e}")
            return False

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _read_file_safe(filepath: str) -> Optional[str]:
        """Read a file, returning None if it doesn't exist."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        except (FileNotFoundError, PermissionError):
            return None

    @staticmethod
    def _index_directory(directory: str) -> list:
        """
        Create a file index of a directory (recursive).

        Returns:
            List of relative file paths.
        """
        if not os.path.isdir(directory):
            return []

        files = []
        for root, dirs, filenames in os.walk(directory):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for filename in sorted(filenames):
                if filename.startswith("."):
                    continue
                rel_path = os.path.relpath(
                    os.path.join(root, filename), directory
                )
                files.append(rel_path)
        return files
