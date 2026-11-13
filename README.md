# Masri Engine

**A generic, configuration-driven AI agent engine for managing software projects.**

Masri Engine is a source-available (non-commercial) framework that transforms AI agent configurations into a modular, multi-project background worker system. Define your project's identity, rules, knowledge, and workflows in a simple configuration directory, and the engine handles the rest — from GitLab integration to autonomous task processing.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration Guide](#configuration-guide)
- [Project Structure](#project-structure)
- [Background Worker](#background-worker)
- [Production Deployment](#production-deployment)
- [Developer Guide](#developer-guide)
- [API Reference](#api-reference)
- [Migration from v1](#migration-from-v1)
- [License](#license)

---

## Features

- **Configuration-Driven**: Define projects via JSON config + markdown files — no code changes needed
- **Multi-Project**: One engine deployment manages multiple projects simultaneously
- **GitLab Integration**: Full API client for issues, merge requests, wikis, users, and more
- **Background Worker**: Runs as a headless daemon under Supervisord or systemd
- **Credential Isolation**: All secrets live in `.env` — zero sensitive data in the codebase
- **Extensible**: Add custom rules, workflows, skills, and knowledge per project
- **Structured Logging**: JSON or plain text logs for easy integration with log aggregators
- **Project Scaffolding**: Create new project configs with a single command

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Masri Engine                        │
│                                                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────┐  │
│  │  Worker   │───▶│  Engine   │───▶│  GitLab Client  │  │
│  │  (Daemon) │    │  (Core)  │    │  (API)           │  │
│  └──────────┘    └──────────┘    └──────────────────┘  │
│       │               │                                 │
│       │               ▼                                 │
│       │         ┌──────────┐    ┌──────────────────┐   │
│       │         │  Config  │    │   Git Utils       │   │
│       │         │  Loader  │    │   (Repo Detection)│   │
│       │         └──────────┘    └──────────────────┘   │
│       │               │                                 │
│       ▼               ▼                                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │              projects/                           │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │   │
│  │  │Project A │  │Project B │  │Project C │     │   │
│  │  │config.json│  │config.json│  │config.json│     │   │
│  │  │persona.md│  │persona.md│  │persona.md│     │   │
│  │  │rules/    │  │rules/    │  │rules/    │     │   │
│  │  │knowledge/│  │knowledge/│  │knowledge/│     │   │
│  │  │workflows/│  │workflows/│  │workflows/│     │   │
│  │  └──────────┘  └──────────┘  └──────────┘     │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

The engine separates concerns into three layers:

1. **`core/`** — Generic, project-agnostic engine modules
2. **`projects/{name}/`** — Per-project configuration directories
3. **`workers/`** — Background daemon that processes all projects

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/your-org/masri-engine.git
cd masri-engine

# 2. Set up credentials
cp .env.example .env
# Edit .env with your GitLab URL and token

# 3. Create a new project
python3 scripts/create_project.py my-project --name "My Project"

# 4. Configure your project
# Edit projects/my-project/project.config.json
# Set gitlab.project_id (or github.owner/repo), agent identity, team members, etc.
# python scripts/create_project.py my-new-project --name "My New Project"


# 5. Verify LLM connectivity
python3 test_llm.py

# 6. Run the worker
python3 -m workers.worker
```

---

## Installation

### Prerequisites

- **Python 3.10+**
- **Git** (for repository detection)
- **GitLab instance** with API access (Personal Access Token)

### Setup

```bash
# Clone
git clone https://github.com/your-org/masri-engine.git
cd masri-engine

# (Optional) Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# (Optional) Install python-dotenv for .env file support
pip install python-dotenv

# Configure credentials
cp .env.example .env
```

### `.env` Configuration

Edit `.env` with your values:

```env
# GitLab
GITLAB_URL=https://gitlab.example.com
GITLAB_PRIVATE_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx

# Agent Identity
AGENT_NAME=MyAgent
AGENT_EMAIL=agent@example.com

# Worker
WORKER_POLL_INTERVAL_SECONDS=300
WORKER_MODE=sequential
```

> **Important**: Never commit the `.env` file. It is already in `.gitignore`.

---

## Configuration Guide

### Creating a New Project

The fastest way:

```bash
python3 scripts/create_project.py my-app --name "My Application"
```

This creates `projects/my-app/` from the example template with all required files.

### Project Configuration File

Each project requires a `project.config.json`:

```json
{
  "project_name": "My Application",
  "project_slug": "my-app",
  "description": "A web application",
  "language": "en",

  "gitlab": {
    "project_id": 42,
    "additional_projects": {
      "shared-lib": 43
    }
  },

  "agent": {
    "name": "Atlas",
    "email": "atlas@mycompany.com"
  },

  "git": {
    "repositories": ["/var/www/html/my-app"],
    "commit_format": "ticket-conventional",
    "branch_format": "feature/#{ticket_id}-{title_kebab}",
    "ticket_language": "en"
  },

  "team": {
    "default_reviewer": "jane",
    "members": [
      { "name": "Jane Doe", "gitlab_username": "jane", "role": "lead" }
    ]
  },

  "labels": {
    "doing": "In Progress",
    "testing": "QA Review",
    "todo": "Backlog"
  }
}
```

### Project Directory Structure

Each project directory follows this structure:

```
projects/my-app/
├── project.config.json    # Project configuration (required)
├── persona.md             # Agent persona/identity
├── context.md             # Project context and constraints
├── STATUS.md              # Current progress (handover state)
├── ONBOARDING.md          # Session startup instructions
├── LESSONS_LEARNED.md     # Known pitfalls and insights
├── rules/                 # Project-specific behavioral rules
│   └── code_standards/    # Language-specific code standards
├── knowledge/             # Domain knowledge base
│   └── users/             # Team member profiles
├── workflows/             # Process definitions
│   └── learned/           # Auto-generated workflows
├── skills/                # Complex skills with scripts
│   └── my_skill/
│       ├── SKILL.md
│       └── scripts/
├── templates/             # Reusable templates
└── logs/                  # Runtime logs
```

### Validating Configuration

```bash
# Validate a single config
python3 scripts/validate_config.py projects/my-app/project.config.json

# Validate all projects
python3 scripts/validate_config.py --all
```

### Verifying LLM Connections

You can test that the engine successfully loads the project configuration and connects to the configured LLM provider (local Ollama instance or external APIs like OpenAI, Gemini, and Anthropic) using:

```bash
python3 test_llm.py
```

---

## Project Structure

```
masri-engine/
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── LICENSE                   # MS-NC-1.0 Non-Commercial License
├── README.md                 # This file
├── test_llm.py               # AI/LLM connectivity test script
│
├── core/                     # Generic engine (project-agnostic)
│   ├── __init__.py           # Package init + version
│   ├── config_loader.py      # Configuration loading & validation
│   ├── engine.py             # Main agent engine
│   ├── gitlab_client.py      # GitLab API client
│   ├── git_utils.py          # Git operations & repo detection
│   ├── logger.py             # Structured logging
│   └── ticket_auditor.py     # Ticket audit & cleanup
│
├── config/                   # Configuration schema
│   ├── schema.json           # JSON Schema for project configs
│   └── defaults.json         # Default values for optional fields
│
├── workers/                  # Background worker system
│   ├── __init__.py
│   ├── worker.py             # Main daemon loop
│   ├── project_processor.py  # Per-project processing
│   └── scheduler.py          # Scheduling utilities
│
├── projects/                 # Project configurations
│   ├── _example/             # Example project template
│   └── _meoshop_example/     # Advanced example (MEO-Shop)
│
├── scripts/                  # Utility scripts
│   ├── create_project.py     # Scaffold new projects
│   └── validate_config.py    # Validate configurations
│
├── deploy/                   # Deployment configurations
│   ├── supervisord.conf      # Supervisord config
│   └── systemd/
│       └── masri-engine.service
│
└── logs/                     # Runtime logs (gitignored)
```

---

## Background Worker

### Running Locally

```bash
# Direct execution
python3 -m workers.worker

# With custom settings
WORKER_POLL_INTERVAL_SECONDS=60 WORKER_MODE=sequential python3 -m workers.worker
```

### Worker Modes

| Mode         | Description                                           |
| ------------ | ----------------------------------------------------- |
| `sequential` | Process projects one at a time (default, recommended) |
| `concurrent` | Process multiple projects in parallel (thread pool)   |

### Worker Lifecycle

1. **Discover** — Scans `projects/` for enabled `project.config.json` files
2. **Initialize** — Creates an `AgentEngine` per project with its config
3. **Process** — Checks for assigned GitLab issues and processes them
4. **Report** — Logs results and updates STATUS.md
5. **Sleep** — Waits for `WORKER_POLL_INTERVAL_SECONDS`
6. **Repeat** — Loops until SIGTERM/SIGINT

---

## Production Deployment

### Supervisord

```bash
# 1. Install supervisor
pip install supervisor

# 2. Copy config
sudo cp deploy/supervisord.conf /etc/supervisor/conf.d/masri-engine.conf

# 3. Create log directory
sudo mkdir -p /var/log/masri-engine
sudo chown www-data:www-data /var/log/masri-engine

# 4. Deploy engine
sudo cp -r . /opt/masri-engine
sudo cp .env /opt/masri-engine/.env

# 5. Load and start
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start masri-engine

# 6. Monitor
sudo supervisorctl status masri-engine
sudo tail -f /var/log/masri-engine/access.log
```

### Systemd

```bash
# 1. Copy service file
sudo cp deploy/systemd/masri-engine.service /etc/systemd/system/

# 2. Deploy engine + .env
sudo cp -r . /opt/masri-engine
sudo cp .env /opt/masri-engine/.env

# 3. Enable and start
sudo systemctl daemon-reload
sudo systemctl enable masri-engine
sudo systemctl start masri-engine

# 4. Monitor
sudo systemctl status masri-engine
sudo journalctl -u masri-engine -f
```

---

## Developer Guide

### Adding a Custom Skill

1. Create `projects/my-app/skills/my_skill/SKILL.md`
2. Optionally add scripts: `projects/my-app/skills/my_skill/scripts/`
3. Reference in workflows: `skills/my_skill/SKILL.md`

### Adding a Custom Workflow

1. Create `projects/my-app/workflows/my_workflow.md`
2. Follow the workflow format:

```markdown
---
description: What this workflow does
---

# My Workflow

## Steps

1. First step
2. Second step
3. ...
```

### Adding Knowledge

1. Create markdown files in `projects/my-app/knowledge/`
2. Organize by topic area (e.g., `knowledge/architecture/`, `knowledge/domain/`)

### Extending the GitLab Client

```python
from core.gitlab_client import GitLabClient

client = GitLabClient(
    gitlab_url="https://gitlab.example.com",
    private_token="glpat-...",
    default_project_id=42
)

# List issues
issues = client.list_issues(search="bug")

# Create an issue
result = client.create_issue("Fix login page", "The login button doesn't work")
```

### Using the Config Loader

```python
from core.config_loader import load_project_config, discover_projects

# Load a single project
config = load_project_config("./projects/my-app")
print(config.project_name)  # "My Application"
print(config.gitlab.project_id)  # 42

# Discover all projects
projects = discover_projects("./projects")
for p in projects:
    print(f"{p.project_slug}: {p.gitlab.project_id}")
```

---

## API Reference

### GitLabClient

| Method                                        | Description             |
| --------------------------------------------- | ----------------------- |
| `list_issues(search, labels, state)`          | List project issues     |
| `get_issue(iid)`                              | Get issue details       |
| `create_issue(title, description)`            | Create a new issue      |
| `update_issue(iid, data)`                     | Update an issue         |
| `add_label(iid, label)`                       | Add a label to an issue |
| `remove_label(iid, label)`                    | Remove a label          |
| `assign_user(iid, username)`                  | Assign a user           |
| `comment_issue(iid, body)`                    | Add a comment           |
| `create_merge_request(source, target, title)` | Create an MR            |
| `link_issues(source_iid, target_iid)`         | Link two issues         |
| `list_users(search)`                          | Search for users        |

### ProjectConfig

| Property       | Type         | Description                |
| -------------- | ------------ | -------------------------- |
| `project_name` | str          | Human-readable name        |
| `project_slug` | str          | URL-safe identifier        |
| `gitlab`       | GitLabConfig | GitLab connection settings |
| `agent`        | AgentConfig  | Agent identity             |
| `git`          | GitConfig    | Git workflow settings      |
| `team`         | TeamConfig   | Team members and reviewer  |
| `labels`       | LabelsConfig | GitLab label mappings      |
| `paths`        | PathsConfig  | Directory conventions      |

---

## Migration from v1

If you're migrating from the original hardcoded Masri agent:

1. **Create a project config**: Use `projects/_meoshop_example/` as reference
2. **Move project-specific files**: Knowledge, skills, workflows → `projects/your-project/`
3. **Update `.env`**: Move credentials from `config.json` to `.env`
4. **Remove hardcoded references**: The engine-level rules are now generic

See `projects/_meoshop_example/` for a complete migration example.

---

## License

This project is licensed under the **Masri Systems Non-Commercial Source-Available License (MS-NC-1.0)** — see the [LICENSE](LICENSE) file for details.

- Permits personal, private, academic, and non-profit educational use
- Prohibits use in any business, agency, or commercial environment without a separate commercial license (`hallo@masrisystems.com`)
