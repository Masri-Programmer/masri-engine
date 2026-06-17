#!/usr/bin/env python3
"""
Masri Engine — Project Scaffolding Script

Creates a new project configuration directory with all required
template files, ready for customization.

Usage:
    python3 scripts/create_project.py <project-slug> [--name "Project Name"]

Example:
    python3 scripts/create_project.py my-app --name "My Application"
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


def create_project(slug: str, name: str = None, projects_dir: str = None):
    """
    Scaffold a new project from the _example template.

    Args:
        slug: URL-safe project identifier (e.g. 'my-app')
        name: Human-readable project name (defaults to slug)
        projects_dir: Path to the projects directory
    """
    engine_root = Path(__file__).parent.parent
    projects_dir = Path(projects_dir) if projects_dir else engine_root / "projects"
    example_dir = projects_dir / "_example"
    target_dir = projects_dir / slug

    name = name or slug.replace("-", " ").replace("_", " ").title()

    # Validate
    if not example_dir.exists():
        print(f"Error: Example project not found at {example_dir}")
        sys.exit(1)

    if target_dir.exists():
        print(f"Error: Project directory already exists: {target_dir}")
        sys.exit(1)

    # Copy example template
    print(f"Creating project '{name}' ({slug})...")
    shutil.copytree(str(example_dir), str(target_dir))

    # Update project.config.json with the new slug and name
    config_path = target_dir / "project.config.json"
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    config["project_name"] = name
    config["project_slug"] = slug
    config["description"] = f"Configuration for {name}"

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # Update STATUS.md
    status_path = target_dir / "STATUS.md"
    if status_path.exists():
        content = status_path.read_text(encoding="utf-8")
        content = content.replace("Example Project", name)
        status_path.write_text(content, encoding="utf-8")

    # Update ONBOARDING.md
    onboarding_path = target_dir / "ONBOARDING.md"
    if onboarding_path.exists():
        content = onboarding_path.read_text(encoding="utf-8")
        content = content.replace("Example Project", name)
        onboarding_path.write_text(content, encoding="utf-8")

    print(f"\n✅ Project created at: {target_dir}")
    print(f"\nNext steps:")
    print(f"  1. Edit {config_path}")
    print(f"     - Set your GitLab project_id")
    print(f"     - Configure agent identity")
    print(f"     - Add team members")
    print(f"  2. Edit {target_dir / 'persona.md'}")
    print(f"  3. Set credentials in .env:")
    print(f"     - GITLAB_URL=https://your-gitlab.com")
    print(f"     - GITLAB_PRIVATE_TOKEN=glpat-...")
    print(f"  4. Start the worker: python3 -m workers.worker")


def main():
    parser = argparse.ArgumentParser(
        description="Create a new Masri Engine project configuration"
    )
    parser.add_argument(
        "slug",
        help="Project slug (URL-safe identifier, e.g. 'my-app')"
    )
    parser.add_argument(
        "--name",
        help="Human-readable project name (defaults to slug, title-cased)"
    )
    parser.add_argument(
        "--projects-dir",
        help="Override projects directory path"
    )

    args = parser.parse_args()
    create_project(args.slug, args.name, args.projects_dir)


if __name__ == "__main__":
    main()
