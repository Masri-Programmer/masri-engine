"""
Masri Engine — Ticket Auditor

Analyzes GitLab issues to identify stale, incomplete, duplicate,
or already-resolved tickets. Configuration-driven — uses GitLabClient
instead of duplicating HTTP logic.

Refactored from the original audit_tickets.py.
"""

from typing import Optional


class TicketAuditor:
    """
    Audits a project's GitLab issues to identify cleanup candidates.

    All project-specific settings (project ID, labels, etc.) come from
    the injected config and GitLabClient.
    """

    def __init__(self, gitlab_client, config=None, logger=None):
        """
        Initialize the auditor.

        Args:
            gitlab_client: A GitLabClient instance.
            config: Optional ProjectConfig for label mappings.
            logger: Optional EngineLogger for structured logging.
        """
        self.client = gitlab_client
        self.config = config
        self.logger = logger

    def audit(self, project_id: int = None, per_page: int = 100) -> dict:
        """
        Run a full ticket audit and return categorized results.

        Args:
            project_id: Override project ID (uses client default if None).
            per_page: Max issues to fetch.

        Returns:
            Dict with keys: 'to_close', 'needs_info', 'stale', 'duplicates', 'total'
        """
        issues = self.client.list_issues(
            state="opened", per_page=per_page, project_id=project_id
        )

        if self.logger:
            self.logger.info(f"Auditing {len(issues)} open tickets")

        candidates = {
            "to_close": [],
            "needs_info": [],
            "stale": [],
            "duplicates": [],
            "total": len(issues),
        }

        titles = {}
        done_label = self._get_done_labels()

        for issue in issues:
            iid = issue["iid"]
            title = issue["title"]
            desc = issue.get("description") or ""
            labels = issue.get("labels", [])

            # Check for empty/short description
            if len(desc.strip()) < 10:
                candidates["needs_info"].append(self._issue_summary(issue))

            # Check for test/nonsense titles
            lower_title = title.lower().strip()
            nonsense_indicators = ["test", "hallo", "asdf", "xxx", "todo", "untitled"]
            if any(indicator in lower_title for indicator in nonsense_indicators):
                candidates["to_close"].append(self._issue_summary(issue))

            # Check if already marked as done
            if any(label in done_label for label in labels):
                candidates["to_close"].append(self._issue_summary(issue))

            # Check for duplicate titles
            if title in titles:
                candidates["duplicates"].append({
                    "issue": self._issue_summary(issue),
                    "possible_duplicate_of": self._issue_summary(titles[title]),
                })
            titles[title] = issue

        # Deduplicate to_close
        seen_iids = set()
        deduped = []
        for item in candidates["to_close"]:
            if item["iid"] not in seen_iids:
                seen_iids.add(item["iid"])
                deduped.append(item)
        candidates["to_close"] = deduped

        return candidates

    def format_report(self, audit_result: dict) -> str:
        """
        Format the audit result as a human-readable report.

        Args:
            audit_result: Output from self.audit()

        Returns:
            Formatted string report.
        """
        lines = [
            f"=== TICKET AUDIT REPORT ===",
            f"Total open tickets: {audit_result['total']}\n",
        ]

        if audit_result["to_close"]:
            lines.append("--- CANDIDATES: CLOSE (Irrelevant / Done / Nonsense) ---")
            for item in audit_result["to_close"]:
                lines.append(f"  #{item['iid']} - {item['title']} "
                             f"(Labels: {', '.join(item['labels'])})")
            lines.append("")

        if audit_result["needs_info"]:
            lines.append("--- CANDIDATES: NEEDS INFO (Missing Description) ---")
            close_iids = {i["iid"] for i in audit_result["to_close"]}
            for item in audit_result["needs_info"]:
                if item["iid"] not in close_iids:
                    lines.append(f"  #{item['iid']} - {item['title']}")
            lines.append("")

        if audit_result["duplicates"]:
            lines.append("--- CANDIDATES: DUPLICATES ---")
            for dup in audit_result["duplicates"]:
                lines.append(
                    f"  #{dup['issue']['iid']} - {dup['issue']['title']} "
                    f"(possible duplicate of #{dup['possible_duplicate_of']['iid']})"
                )
            lines.append("")

        if not any([audit_result["to_close"], audit_result["needs_info"],
                    audit_result["duplicates"]]):
            lines.append("✅ No cleanup candidates found — backlog looks healthy!")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_done_labels(self) -> set:
        """Get the set of labels that indicate a ticket is done."""
        done_labels = {"Done", "Fertig", "Closed", "Resolved"}
        if self.config and self.config.labels:
            done_labels.add(self.config.labels.done)
        return done_labels

    @staticmethod
    def _issue_summary(issue: dict) -> dict:
        """Extract a summary dict from a full issue object."""
        return {
            "iid": issue["iid"],
            "title": issue["title"],
            "labels": issue.get("labels", []),
            "author": issue.get("author", {}).get("name", "unknown"),
            "web_url": issue.get("web_url", ""),
        }
