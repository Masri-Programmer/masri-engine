"""
Masri Engine — Configuration Loader

Loads, validates, and merges project configurations from:
1. Environment variables (.env)
2. Global defaults (config/defaults.json)
3. Per-project config (projects/{name}/project.config.json)

The resulting ProjectConfig dataclass is the single source of truth
injected into all engine components.
"""

import json
import os
import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class GitLabConfig:
    """GitLab connection settings for a project."""
    url: str
    private_token: str
    project_id: int
    additional_projects: dict = field(default_factory=dict)


@dataclass
class GitHubConfig:
    """GitHub connection settings for a project."""
    owner: str
    repo: str
    private_token: str
    url: str = "https://api.github.com"
    additional_projects: dict = field(default_factory=dict)


@dataclass
class AgentConfig:
    """Agent identity for a project."""
    name: str
    email: str
    persona_file: str = "persona.md"


@dataclass
class GitConfig:
    """Git workflow settings."""
    repositories: list = field(default_factory=list)
    commit_format: str = "conventional"
    branch_format: str = "feature/#{ticket_id}-{title_kebab}"
    ticket_language: str = "en"


@dataclass
class TeamMember:
    """A team member definition."""
    name: str
    gitlab_username: str = ""
    github_username: str = ""
    username: str = ""
    role: str = "developer"


@dataclass
class TeamConfig:
    """Team configuration."""
    default_reviewer: Optional[str] = None
    members: list = field(default_factory=list)


@dataclass
class LabelsConfig:
    """Maps logical label names to GitLab label strings."""
    doing: str = "Doing"
    testing: str = "Testing"
    todo: str = "To Do"
    done: str = "Done"
    _extra: dict = field(default_factory=dict)

    def get(self, key: str, default: str = "") -> str:
        """Get a label by logical name."""
        if hasattr(self, key):
            return getattr(self, key)
        return self._extra.get(key, default)


@dataclass
class PathsConfig:
    """Path conventions for a project."""
    plans_dir: str = "docs/plans/"
    logs_dir: str = "logs/"
    scan_directories: list = field(default_factory=list)


@dataclass
class AIConfig:
    """Configuration for LLM integration (Ollama, OpenAI, Gemini, Anthropic)."""
    provider: str
    model: str = ""
    url: str = ""
    private_token: str = ""
    temperature: float = 0.7
    max_tokens: int = 2048


@dataclass
class ProjectConfig:
    """
    Complete configuration for a single project.
    This is the object injected into AgentEngine and all core modules.
    """
    project_name: str
    project_slug: str
    project_dir: str  # Absolute path to the project config directory
    description: str = ""
    language: str = "en"
    enabled: bool = True

    gitlab: Optional[GitLabConfig] = None
    github: Optional[GitHubConfig] = None
    ai: Optional[AIConfig] = None
    agent: AgentConfig = field(default_factory=lambda: AgentConfig("Agent", "agent@example.com"))
    git: GitConfig = field(default_factory=GitConfig)
    team: TeamConfig = field(default_factory=TeamConfig)
    labels: LabelsConfig = field(default_factory=LabelsConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)

    @property
    def platform(self) -> str:
        """Get the active issue tracking platform ('gitlab' or 'github')."""
        if self.github is not None:
            return "github"
        return "gitlab"

    def resolve_path(self, relative_path: str) -> str:
        """Resolve a relative path against the project directory."""
        return str(Path(self.project_dir) / relative_path)

    def get_persona_path(self) -> str:
        """Get the absolute path to the persona file."""
        return self.resolve_path(self.agent.persona_file)

    def get_status_path(self) -> str:
        return self.resolve_path("STATUS.md")

    def get_context_path(self) -> str:
        return self.resolve_path("context.md")

    def get_onboarding_path(self) -> str:
        return self.resolve_path("ONBOARDING.md")

    def get_lessons_learned_path(self) -> str:
        return self.resolve_path("LESSONS_LEARNED.md")

    def get_rules_dir(self) -> str:
        return self.resolve_path("rules")

    def get_knowledge_dir(self) -> str:
        return self.resolve_path("knowledge")

    def get_workflows_dir(self) -> str:
        return self.resolve_path("workflows")

    def get_skills_dir(self) -> str:
        return self.resolve_path("skills")

    def get_templates_dir(self) -> str:
        return self.resolve_path("templates")


# ---------------------------------------------------------------------------
# Loader functions
# ---------------------------------------------------------------------------

def _deep_merge(base: dict, override: dict) -> dict:
    """
    Deep-merge two dictionaries.
    Values in 'override' take precedence over 'base'.
    """
    result = copy.deepcopy(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def _load_json(path: str) -> dict:
    """Load a JSON file, returning an empty dict if not found."""
    filepath = Path(path)
    if not filepath.exists():
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _resolve_gitlab_token(config_data: dict) -> str:
    """
    Resolve the GitLab private token.
    Priority: project-specific env var > global GITLAB_PRIVATE_TOKEN env var.
    """
    gitlab_section = config_data.get("gitlab", {})
    token_env_var = gitlab_section.get("private_token_env", "GITLAB_PRIVATE_TOKEN")
    token = os.environ.get(token_env_var, "")
    if not token:
        token = os.environ.get("GITLAB_PRIVATE_TOKEN", "")
    return token


def _resolve_gitlab_url(config_data: dict) -> str:
    """
    Resolve the GitLab URL.
    Priority: project config > GITLAB_URL env var.
    """
    gitlab_section = config_data.get("gitlab", {})
    url = gitlab_section.get("url", "")
    if not url:
        url = os.environ.get("GITLAB_URL", "")
    return url


def _resolve_github_token(config_data: dict) -> str:
    """
    Resolve the GitHub personal access token.
    Priority: project-specific env var > global GITHUB_TOKEN / GITHUB_PAT env vars.
    """
    github_section = config_data.get("github", {})
    token_env_var = github_section.get("private_token_env", "GITHUB_TOKEN")
    token = os.environ.get(token_env_var, "")
    if not token:
        token = os.environ.get("GITHUB_TOKEN", "") or os.environ.get("GITHUB_PAT", "")
    return token


def _resolve_github_url(config_data: dict) -> str:
    """
    Resolve the GitHub API URL.
    Priority: project config > GITHUB_API_URL env var.
    """
    github_section = config_data.get("github", {})
    url = github_section.get("url", "https://api.github.com")
    if not url or url == "https://api.github.com":
        url = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    return url



def _resolve_ai_token(config_data: dict) -> str:
    """Resolve the API key for the AI provider."""
    ai_section = config_data.get("ai", {})
    provider = ai_section.get("provider", "").lower() if ai_section else ""
    
    # Priority:
    # 1. Project config defined env var
    # 2. Env var specific to provider (e.g. GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY)
    # 3. Fallback to AI_API_KEY env var
    token_env_var = ai_section.get("api_key_env") if ai_section else None
    if token_env_var:
        token = os.environ.get(token_env_var, "")
        if token:
            return token
            
    if provider == "openai":
        return os.environ.get("OPENAI_API_KEY", "") or os.environ.get("AI_API_KEY", "")
    elif provider == "gemini":
        return os.environ.get("GEMINI_API_KEY", "") or os.environ.get("AI_API_KEY", "")
    elif provider == "anthropic":
        return os.environ.get("ANTHROPIC_API_KEY", "") or os.environ.get("AI_API_KEY", "")
    return os.environ.get("AI_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "") or os.environ.get("ANTHROPIC_API_KEY", "")


def _resolve_ai_url(config_data: dict) -> str:
    """Resolve the base URL for the AI provider."""
    ai_section = config_data.get("ai", {})
    provider = ai_section.get("provider", "").lower() if ai_section else ""
    url = ai_section.get("url") if ai_section else None
    if url:
        return url
        
    # Check env vars
    env_url = os.environ.get("AI_API_URL")
    if env_url:
        return env_url
        
    # Standard defaults
    if provider == "ollama":
        return "http://localhost:11434"
    elif provider == "openai":
        return "https://api.openai.com"
    elif provider == "gemini":
        return "https://generativelanguage.googleapis.com"
    elif provider == "anthropic":
        return "https://api.anthropic.com"
    return ""


def _resolve_agent_identity(config_data: dict) -> tuple:
    """
    Resolve agent name and email.
    Priority: project config > env vars.
    """
    agent_section = config_data.get("agent", {})
    name = agent_section.get("name", "") or os.environ.get("AGENT_NAME", "Agent")
    email = agent_section.get("email", "") or os.environ.get("AGENT_EMAIL", "agent@example.com")
    return name, email


def load_project_config(project_dir: str, engine_root: str = None) -> ProjectConfig:
    """
    Load a complete ProjectConfig from a project directory.

    Args:
        project_dir: Absolute path to the project configuration directory.
        engine_root: Absolute path to the engine root (for loading defaults).
                     If None, derived from this file's location.

    Returns:
        A fully-resolved ProjectConfig dataclass.

    Raises:
        FileNotFoundError: If project.config.json does not exist.
        ValueError: If required fields are missing.
    """
    project_dir = str(Path(project_dir).resolve())

    if engine_root is None:
        engine_root = str(Path(__file__).parent.parent.resolve())

    # 1. Load defaults
    defaults_path = os.path.join(engine_root, "config", "defaults.json")
    defaults = _load_json(defaults_path)

    # 2. Load project config
    config_path = os.path.join(project_dir, "project.config.json")
    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Project config not found: {config_path}\n"
            f"Create a project.config.json in {project_dir}"
        )
    project_data = _load_json(config_path)

    # 3. Merge: defaults ← project
    merged = _deep_merge(defaults, project_data)

    # 4. Validate required fields
    if "project_name" not in merged or not merged["project_name"]:
        raise ValueError(f"'project_name' is required in {config_path}")
    if "project_slug" not in merged or not merged["project_slug"]:
        raise ValueError(f"'project_slug' is required in {config_path}")

    has_gitlab = "gitlab" in merged and "project_id" in merged["gitlab"]
    has_github = "github" in merged and "owner" in merged["github"] and "repo" in merged["github"]
    if not (has_gitlab or has_github):
        raise ValueError(f"Either 'gitlab.project_id' or 'github.owner' and 'github.repo' are required in {config_path}")

    # 5. Resolve credentials from environment
    agent_name, agent_email = _resolve_agent_identity(merged)

    # 6. Build platform-specific configs
    gitlab_config = None
    if has_gitlab:
        gitlab_url = _resolve_gitlab_url(merged)
        gitlab_token = _resolve_gitlab_token(merged)
        gitlab_data = merged.get("gitlab", {})
        gitlab_config = GitLabConfig(
            url=gitlab_url,
            private_token=gitlab_token,
            project_id=int(gitlab_data["project_id"]),
            additional_projects=gitlab_data.get("additional_projects", {})
        )

    github_config = None
    if has_github:
        github_url = _resolve_github_url(merged)
        github_token = _resolve_github_token(merged)
        github_data = merged.get("github", {})
        github_config = GitHubConfig(
            url=github_url,
            private_token=github_token,
            owner=github_data["owner"],
            repo=github_data["repo"],
            additional_projects=github_data.get("additional_projects", {})
        )

    agent_data = merged.get("agent", {})
    git_data = merged.get("git", {})
    team_data = merged.get("team", {})
    labels_data = merged.get("labels", {})
    paths_data = merged.get("paths", {})

    # Parse team members
    members = []
    for m in team_data.get("members", []):
        members.append(TeamMember(
            name=m.get("name", ""),
            gitlab_username=m.get("gitlab_username", ""),
            github_username=m.get("github_username", ""),
            username=m.get("username", ""),
            role=m.get("role", "developer")
        ))

    # Parse labels (extract known + extra)
    known_labels = {"doing", "testing", "todo", "done"}
    extra_labels = {k: v for k, v in labels_data.items() if k not in known_labels}

    config = ProjectConfig(
        project_name=merged["project_name"],
        project_slug=merged["project_slug"],
        project_dir=project_dir,
        description=merged.get("description", ""),
        language=merged.get("language", "en"),
        enabled=merged.get("enabled", True),
        gitlab=gitlab_config,
        github=github_config,
        agent=AgentConfig(
            name=agent_name,
            email=agent_email,
            persona_file=agent_data.get("persona_file", "persona.md")
        ),
        git=GitConfig(
            repositories=git_data.get("repositories", []),
            commit_format=git_data.get("commit_format", "conventional"),
            branch_format=git_data.get("branch_format", "feature/#{ticket_id}-{title_kebab}"),
            ticket_language=git_data.get("ticket_language", "en")
        ),
        team=TeamConfig(
            default_reviewer=team_data.get("default_reviewer"),
            members=members
        ),
        labels=LabelsConfig(
            doing=labels_data.get("doing", "Doing"),
            testing=labels_data.get("testing", "Testing"),
            todo=labels_data.get("todo", "To Do"),
            done=labels_data.get("done", "Done"),
            _extra=extra_labels
        ),
        paths=PathsConfig(
            plans_dir=paths_data.get("plans_dir", "docs/plans/"),
            logs_dir=paths_data.get("logs_dir", "logs/"),
            scan_directories=paths_data.get("scan_directories", [])
        )
    )

    # Parse AI Config if present in config or environment
    ai_config = None
    ai_data = merged.get("ai")
    ai_provider = (ai_data.get("provider") if ai_data else None) or os.environ.get("AI_PROVIDER")
    if ai_provider:
        ai_data_dict = ai_data or {}
        ai_model = ai_data_dict.get("model", "") or os.environ.get("AI_MODEL", "")
        ai_url = _resolve_ai_url(merged)
        ai_token = _resolve_ai_token(merged)
        ai_config = AIConfig(
            provider=ai_provider.lower(),
            model=ai_model,
            url=ai_url,
            private_token=ai_token,
            temperature=float(ai_data_dict.get("temperature", 0.7)),
            max_tokens=int(ai_data_dict.get("max_tokens", 2048))
        )
    config.ai = ai_config

    return config


def discover_projects(projects_dir: str, engine_root: str = None) -> list:
    """
    Discover all project configurations in a directory.

    Scans for subdirectories containing a project.config.json file.
    Skips directories starting with '.' or '__'.

    Args:
        projects_dir: Path to the projects directory.
        engine_root: Path to the engine root.

    Returns:
        List of ProjectConfig objects (only enabled projects).
    """
    projects_dir = str(Path(projects_dir).resolve())
    configs = []

    if not os.path.isdir(projects_dir):
        return configs

    for entry in sorted(os.listdir(projects_dir)):
        entry_path = os.path.join(projects_dir, entry)

        # Skip non-directories and hidden/special dirs
        if not os.path.isdir(entry_path):
            continue
        if entry.startswith(".") or entry.startswith("__"):
            continue

        # Check for config file
        config_file = os.path.join(entry_path, "project.config.json")
        if not os.path.exists(config_file):
            continue

        try:
            config = load_project_config(entry_path, engine_root)
            if config.enabled:
                configs.append(config)
        except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
            # Log but don't crash — one bad config shouldn't break everything
            print(f"[WARN] Skipping project in {entry_path}: {e}")

    return configs
