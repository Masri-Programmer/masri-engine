#!/bin/bash
# Detects which git standards to apply based on current repository
# Usage: ./detect_repository.sh

GIT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null)

if [[ -z "$GIT_ROOT" ]]; then
    echo "ERROR: Not in a git repository"
    exit 1
fi

# Check if in .agent repository
if [[ "$GIT_ROOT" == *"/.agent" ]]; then
    echo "REPOSITORY: .agent"
    echo "STANDARD: code_standards/git.md (Conventional Commits)"
    echo "FORMAT: feat(scope): subject"
    echo "AUTHOR: Masri <masri@aureon.de>"
    exit 0
fi

# Check if in MEO-Shop main project
if [[ "$GIT_ROOT" == "/var/www/html/meoshop" ]]; then
    echo "REPOSITORY: MEO-Shop (main)"
    echo "STANDARD: git_standards Skill (Ticket-based + Conventional Commits)"
    echo "FORMAT: (#1234) feat(scope): subject"
    echo "AUTHOR: Masri <masri@aureon.de>"
    exit 0
fi

# Check if in Forgeron packages
if [[ "$GIT_ROOT" == *"/vendor/forgeron/"* ]]; then
    echo "REPOSITORY: Forgeron Package"
    echo "STANDARD: git_standards Skill (Ticket-based + Conventional Commits)"
    echo "FORMAT: (#1234) feat(scope): subject"
    echo "AUTHOR: Masri <masri@aureon.de>"
    exit 0
fi

# Check if in MEO packages
if [[ "$GIT_ROOT" == *"/vendor/meo/"* ]]; then
    echo "REPOSITORY: MEO Package"
    echo "STANDARD: git_standards Skill (Ticket-based + Conventional Commits)"
    echo "FORMAT: (#1234) feat(scope): subject"
    echo "AUTHOR: Masri <masri@aureon.de>"
    exit 0
fi

# Default: General standards
echo "REPOSITORY: Other"
echo "STANDARD: code_standards/git.md (Conventional Commits)"
echo "FORMAT: feat(scope): subject"
echo "AUTHOR: Masri <masri@aureon.de>"
exit 0
