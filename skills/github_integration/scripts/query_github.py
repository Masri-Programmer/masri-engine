#!/usr/bin/env python3
"""
Masri Skill Helper — Query GitHub

A command line utility for interacting with GitHub repositories.
Can read settings from a local config.json file or environment variables.
"""

import sys
import os

# Adjust path to import from core
sys.path.append(str(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))))

from core.github_client import GitHubClient, GitHubAPIError

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "../config.json")

def load_config():
    """Load settings from local config.json or fall back to environment variables."""
    config = {}
    if os.path.exists(CONFIG_PATH):
        try:
            import json
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load local config.json: {e}", file=sys.stderr)
            
    # Fallback to environment variables
    owner = config.get("owner") or os.environ.get("GITHUB_OWNER")
    repo = config.get("repo") or os.environ.get("GITHUB_REPO")
    token = config.get("private_token") or os.environ.get("GITHUB_TOKEN") or os.environ.get("GITHUB_PAT")
    url = config.get("github_url") or os.environ.get("GITHUB_API_URL", "https://api.github.com")

    if not owner or not repo or not token:
        print("Error: GITHUB_OWNER, GITHUB_REPO, and GITHUB_TOKEN must be provided", file=sys.stderr)
        print("either in skills/github_integration/config.json or as environment variables.", file=sys.stderr)
        sys.exit(1)

    return GitHubClient(url, token, owner, repo)


def main():
    if len(sys.argv) < 2:
        print("Usage: query_github.py <command> [args...]")
        print("Commands:")
        print("  list_issues [search_term]")
        print("  get_issue <number>")
        print("  list_assigned_issues")
        print("  create_issue <title> [description] [milestone_id] [assignee_username] [labels]")
        print("  update_issue <number> <title|body|state|labels> <value>")
        print("  comment_issue <number> <comment_text>")
        print("  link_issues <source_number> <target_number>")
        print("  list_issue_notes <number>")
        print("  create_merge_request <source_branch> <target_branch> <title> [description]")
        print("  list_projects [search_term]")
        print("  list_users <search_term>")
        sys.exit(1)

    client = load_config()
    command = sys.argv[1]
    args = sys.argv[2:]

    try:
        if command == "list_issues":
            search = args[0] if args else None
            issues = client.list_issues(search=search)
            print(f"Found {len(issues)} issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']} (Labels: {', '.join(issue['labels'])})")

        elif command == "get_issue":
            if not args:
                print("Usage: get_issue <number>")
                sys.exit(1)
            issue = client.get_issue(int(args[0]))
            print(f"Title: {issue['title']}")
            print(f"Description:\n{issue['description']}")
            print(f"State: {issue['state']}")
            print(f"Labels: {', '.join(issue['labels'])}")
            print(f"Assignees: {', '.join(issue['assignees'])}")
            print(f"Web URL: {issue['web_url']}")

        elif command == "list_assigned_issues":
            issues = client.list_assigned_issues()
            print(f"Found {len(issues)} assigned issues:")
            for issue in issues:
                print(f"#{issue['iid']} - {issue['title']}")

        elif command == "create_issue":
            if len(args) < 1:
                print("Usage: create_issue <title> [description] [milestone_id] [assignee_username] [labels]")
                sys.exit(1)
            title = args[0]
            description = args[1] if len(args) > 1 else None
            milestone_id = args[2] if len(args) > 2 else None
            assignee = args[3] if len(args) > 3 else None
            labels = args[4] if len(args) > 4 else None
            
            issue = client.create_issue(title, description, milestone_id, assignee, labels)
            print(f"Created Issue #{issue['iid']}: {issue['web_url']}")

        elif command == "update_issue":
            if len(args) < 3:
                print("Usage: update_issue <number> <title|body|state|labels> <value>")
                sys.exit(1)
            number = int(args[0])
            field = args[1]
            value = args[2]
            
            # If labels, it might be comma-separated list
            if field == "labels" and isinstance(value, str):
                value = [l.strip() for l in value.split(",")]
            
            issue = client.update_issue(number, {field: value})
            print(f"Updated Issue #{issue['iid']}")

        elif command == "comment_issue":
            if len(args) < 2:
                print("Usage: comment_issue <number> <comment_text>")
                sys.exit(1)
            number = int(args[0])
            text = args[1]
            res = client.comment_issue(number, text)
            print(f"Comment added (ID: {res['id']})")

        elif command == "link_issues":
            if len(args) < 2:
                print("Usage: link_issues <source_number> <target_number>")
                sys.exit(1)
            client.link_issues(int(args[0]), int(args[1]))
            print(f"Linked #{args[0]} with #{args[1]}")

        elif command == "list_issue_notes":
            if not args:
                print("Usage: list_issue_notes <number>")
                sys.exit(1)
            notes = client.list_issue_notes(int(args[0]))
            print(f"Found {len(notes)} comments:")
            for note in notes:
                print(f"[{note['author']['name']}]: {note['body']}")

        elif command == "create_merge_request":
            if len(args) < 3:
                print("Usage: create_merge_request <source_branch> <target_branch> <title> [description]")
                sys.exit(1)
            source = args[0]
            target = args[1]
            title = args[2]
            description = args[3] if len(args) > 3 else None
            
            pr = client.create_merge_request(source, target, title, description)
            print(f"Created Pull Request #{pr['iid']}: {pr['web_url']}")

        elif command == "list_projects":
            search = args[0] if args else ""
            repos = client.list_projects(search)
            print(f"Found {len(repos)} repositories:")
            for r in repos:
                print(f"ID: {r['id']} - Name: {r['name']} - Path: {r['path_with_namespace']}")

        elif command == "list_users":
            if not args:
                print("Usage: list_users <search_term>")
                sys.exit(1)
            users = client.list_users(args[0])
            print(f"Found {len(users)} users:")
            for u in users:
                print(f"Username: {u['username']} (ID: {u['id']})")

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    except GitHubAPIError as e:
        print(f"GitHub API Error: {e.status_code} - {e.body}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
