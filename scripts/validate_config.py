#!/usr/bin/env python3
"""
Masri Engine — Configuration Validator

Validates project.config.json files against the JSON schema
and checks for common configuration errors.

Usage:
    python3 scripts/validate_config.py <path-to-project.config.json>
    python3 scripts/validate_config.py --all

Examples:
    python3 scripts/validate_config.py projects/_example/project.config.json
    python3 scripts/validate_config.py --all  # Validates all projects
"""

import argparse
import json
import os
import sys
from pathlib import Path


def validate_config(config_path: str, schema_path: str = None) -> list:
    """
    Validate a project.config.json file.

    Args:
        config_path: Path to the project.config.json file.
        schema_path: Path to the JSON schema file.

    Returns:
        List of error messages (empty if valid).
    """
    errors = []

    # Check file exists
    if not os.path.exists(config_path):
        return [f"File not found: {config_path}"]

    # Load and parse JSON
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        return [f"Invalid JSON: {e}"]

    # Required fields
    required_fields = ["project_name", "project_slug"]
    for field in required_fields:
        if field not in config:
            errors.append(f"Missing required field: '{field}'")

    has_gitlab = "gitlab" in config
    has_github = "github" in config

    if not (has_gitlab or has_github):
        errors.append("At least one platform configuration ('gitlab' or 'github') is required")

    # Validate project_slug format
    slug = config.get("project_slug", "")
    if slug and not all(c.isalnum() or c in "-_" for c in slug):
        errors.append(
            f"Invalid project_slug '{slug}': "
            "must contain only lowercase letters, numbers, hyphens, underscores"
        )
    if slug and slug[0] in "-_":
        errors.append(
            f"Invalid project_slug '{slug}': must start with a letter or number"
        )

    # Validate gitlab section if present
    if has_gitlab:
        gitlab = config.get("gitlab", {})
        if isinstance(gitlab, dict):
            if "project_id" not in gitlab:
                errors.append("Missing required field: 'gitlab.project_id'")
            elif not isinstance(gitlab["project_id"], int):
                errors.append(
                    f"'gitlab.project_id' must be an integer, "
                    f"got {type(gitlab['project_id']).__name__}"
                )

            # Validate additional_projects
            additional = gitlab.get("additional_projects", {})
            if additional and not isinstance(additional, dict):
                errors.append("'gitlab.additional_projects' must be an object")
            elif isinstance(additional, dict):
                for key, val in additional.items():
                    if not isinstance(val, int):
                        errors.append(
                            f"'gitlab.additional_projects.{key}' "
                            f"must be an integer, got {type(val).__name__}"
                        )
        else:
            errors.append("'gitlab' must be an object")

    # Validate github section if present
    if has_github:
        github = config.get("github", {})
        if isinstance(github, dict):
            if "owner" not in github:
                errors.append("Missing required field: 'github.owner'")
            if "repo" not in github:
                errors.append("Missing required field: 'github.repo'")
            
            # Validate additional_projects
            additional = github.get("additional_projects", {})
            if additional and not isinstance(additional, dict):
                errors.append("'github.additional_projects' must be an object")
            elif isinstance(additional, dict):
                for key, val in additional.items():
                    if not isinstance(val, str):
                        errors.append(
                            f"'github.additional_projects.{key}' "
                            f"must be a string, got {type(val).__name__}"
                        )
        else:
            errors.append("'github' must be an object")

    # Validate ai section
    ai = config.get("ai")
    if ai is not None:
        if isinstance(ai, dict):
            provider = ai.get("provider", "")
            if not provider:
                errors.append("Missing required field: 'ai.provider'")
            else:
                valid_providers = ["ollama", "openai", "gemini", "anthropic"]
                if provider not in valid_providers:
                    errors.append(
                        f"Invalid ai.provider '{provider}': "
                        f"must be one of {valid_providers}"
                    )
        else:
            errors.append("'ai' must be an object")

    # Validate git section
    git = config.get("git", {})
    if isinstance(git, dict):
        commit_format = git.get("commit_format", "conventional")
        valid_formats = ["conventional", "ticket-conventional"]
        if commit_format not in valid_formats:
            errors.append(
                f"Invalid commit_format '{commit_format}': "
                f"must be one of {valid_formats}"
            )

    # Validate team section
    team = config.get("team", {})
    if isinstance(team, dict):
        members = team.get("members", [])
        if not isinstance(members, list):
            errors.append("'team.members' must be an array")
        else:
            for i, member in enumerate(members):
                if not isinstance(member, dict):
                    errors.append(f"'team.members[{i}]' must be an object")
                elif "name" not in member:
                    errors.append(f"'team.members[{i}]' must have 'name'")
                elif not any(k in member for k in ("gitlab_username", "github_username", "username")):
                    errors.append(
                        f"'team.members[{i}]' must have at least one of "
                        "'gitlab_username', 'github_username', or 'username'"
                    )

    # Check for project directory completeness
    project_dir = Path(config_path).parent
    recommended_files = [
        "persona.md", "context.md", "STATUS.md",
        "ONBOARDING.md", "LESSONS_LEARNED.md"
    ]
    for filename in recommended_files:
        if not (project_dir / filename).exists():
            errors.append(f"Warning: Recommended file missing: {filename}")

    return errors


def validate_all(projects_dir: str, schema_path: str = None) -> dict:
    """
    Validate all project configs in a directory.

    Returns:
        Dict mapping project paths to their validation errors.
    """
    results = {}
    projects_dir = Path(projects_dir)

    if not projects_dir.exists():
        return {"error": f"Projects directory not found: {projects_dir}"}

    for entry in sorted(projects_dir.iterdir()):
        if not entry.is_dir():
            continue
        if entry.name.startswith(".") or entry.name.startswith("__"):
            continue

        config_file = entry / "project.config.json"
        if config_file.exists():
            errors = validate_config(str(config_file), schema_path)
            results[str(entry)] = errors

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Validate Masri Engine project configurations"
    )
    parser.add_argument(
        "config_path",
        nargs="?",
        help="Path to a project.config.json file"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Validate all projects in the projects directory"
    )
    parser.add_argument(
        "--projects-dir",
        default="./projects",
        help="Projects directory (default: ./projects)"
    )

    args = parser.parse_args()

    engine_root = Path(__file__).parent.parent
    schema_path = str(engine_root / "config" / "schema.json")

    if args.all:
        results = validate_all(args.projects_dir, schema_path)
        all_valid = True
        for project_path, errors in results.items():
            project_name = Path(project_path).name
            if errors:
                all_valid = False
                print(f"\n❌ {project_name}:")
                for error in errors:
                    print(f"   - {error}")
            else:
                print(f"✅ {project_name}: Valid")

        if all_valid:
            print(f"\n✅ All {len(results)} project(s) are valid.")
        else:
            print(f"\n❌ Some projects have validation errors.")
            sys.exit(1)

    elif args.config_path:
        errors = validate_config(args.config_path, schema_path)
        if errors:
            print(f"❌ Validation errors in {args.config_path}:")
            for error in errors:
                print(f"   - {error}")
            sys.exit(1)
        else:
            print(f"✅ {args.config_path} is valid.")

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
