---
description: Workflow for handling tickets and code changes in vendor packages (e.g. Forgeron, MEO)
---

# Multi-Repo & Vendor Package Workflow

This workflow defines how to handle requirements that affect vendor packages (e.g., `vendor/meo/prinect`, `vendor/forgeron/core`).

## 1. Identify Target Repository

Check if the changes are within the main project or a vendor package.
```bash
# Check current directory to be sure
git rev-parse --show-toplevel
```

## 2. Create Issue in Target Project

If you are modifying a vendor package, **DO NOT** use the main project ticket for commits. You must create a new ticket in the vendor project.

1.  **Identify Project ID**:
    - MEO-Shop: 5
    - Forgeron: 29
    - Prinect: 11 (Example - check via `query_gitlab.py list_projects "prinect"`)

2.  **Create Issue (Language: ENGLISH)**:
    ```bash
    python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py create_issue_in_project <VendorProjectID> "Title" "Description referencing the main ticket"
    ```

3.  **Note the Issue ID (IID)**.

## 3. Link Issues

Link the new Vendor Issue to the Main Project Issue for traceability.

```bash
python3 .agent/skills/gitlab_integration/scripts/query_gitlab.py create_issue_link <VendorProjectID> <VendorIID> 5 <MainTicketID>
```

## 4. Feature Branch in Vendor Repo

1.  Navigate to the vendor directory:
    ```bash
    cd vendor/meo/prinect
    ```

2.  Create Branch using the **Vendor Ticket ID**:
    ```bash
    git checkout -b feature/#<VendorIID>-title-kebab-case
    ```

## 5. Implementation & Commits

1.  Implement changes.
2.  Commit using the **Vendor Ticket ID** and **Author Flag**:
    ```bash
    git commit -m "(#<VendorIID>) fix: ..." --author="Masri <masri@aureon.de>"
    ```

## 6. Push & Merge Request

Push to the vendor repository's origin and create a Merge Request there.
