# Masri Engine — Core Package
"""
Core engine modules for the Masri AI Agent Engine.

This package contains the project-agnostic engine logic:
- config_loader: Load and validate project configurations
- gitlab_client: GitLab API client (environment-driven)
- git_utils: Repository detection and git operations
- engine: Main agent engine (parameterized by config)
- logger: Structured logging
- ticket_auditor: GitLab ticket audit and cleanup
"""

__version__ = "1.0.0"
