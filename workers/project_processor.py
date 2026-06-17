"""
Masri Engine — Project Processor

Handles the per-project processing pipeline within a worker cycle.
Each project gets its own AgentEngine instance, initialized from
its ProjectConfig.
"""

import time

from core.engine import AgentEngine
from core.config_loader import ProjectConfig
from core.logger import EngineLogger, create_logger


class ProjectProcessor:
    """
    Processes a single project within a worker cycle.

    Responsibilities:
    1. Initialize engine from project config
    2. Check for assigned issues
    3. Process each issue through the pipeline
    4. Report results

    Error isolation: failures in one project never propagate to others.
    """

    def __init__(self, config: ProjectConfig, parent_logger: EngineLogger = None):
        """
        Initialize the processor.

        Args:
            config: The project's configuration.
            parent_logger: Optional parent logger for global messages.
        """
        self.config = config
        self.parent_logger = parent_logger
        self.logger = create_logger(config)

    def process(self) -> dict:
        """
        Execute the full processing pipeline for this project.

        Returns:
            Result dict with status, issues processed, and any errors.
        """
        start_time = time.time()
        result = {
            "project": self.config.project_slug,
            "project_name": self.config.project_name,
            "status": "ok",
            "issues_found": 0,
            "issues_processed": 0,
            "errors": [],
        }

        self.logger.info(
            f"Processing project: {self.config.project_name}"
        )

        try:
            # Initialize engine
            engine = AgentEngine(self.config, self.logger)

            # Load context
            engine.load_context()

            # Check for assigned issues
            issues = engine.check_assigned_issues()
            result["issues_found"] = len(issues)

            # Process each issue
            for issue in issues:
                try:
                    issue_result = engine.process_issue(issue)
                    result["issues_processed"] += 1

                    if issue_result.get("status") == "error":
                        result["errors"].append({
                            "iid": issue["iid"],
                            "error": issue_result.get("error", "Unknown"),
                        })

                except Exception as e:
                    self.logger.error(
                        f"Error processing issue #{issue['iid']}: {e}"
                    )
                    result["errors"].append({
                        "iid": issue["iid"],
                        "error": str(e),
                    })

        except Exception as e:
            result["status"] = "error"
            result["errors"].append({"error": str(e)})
            self.logger.error(f"Project processing failed: {e}")

        # Calculate duration
        duration = time.time() - start_time
        result["duration_seconds"] = round(duration, 2)

        # Log summary
        if result["errors"]:
            result["status"] = "partial" if result["issues_processed"] > 0 else "error"

        self.logger.info(
            f"Project processing complete: "
            f"{result['issues_processed']}/{result['issues_found']} issues, "
            f"{len(result['errors'])} errors, "
            f"{result['duration_seconds']}s",
            **result
        )

        return result
