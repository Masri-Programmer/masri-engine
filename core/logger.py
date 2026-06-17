"""
Masri Engine — Structured Logger

Provides per-project structured logging with configurable output
format (JSON or plain text) and destinations (file + stdout).
"""

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


class EngineLogger:
    """
    Project-aware structured logger.

    Creates log files under the project's logs directory and
    optionally outputs to stdout for process managers like Supervisord.
    """

    def __init__(self, project_slug: str = "engine",
                 log_dir: str = "./logs",
                 log_level: str = "INFO",
                 log_format: str = "json",
                 also_stdout: bool = True):
        """
        Initialize the logger.

        Args:
            project_slug: Identifier used in log file names and records.
            log_dir: Directory for log files.
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
            log_format: 'json' for structured JSON lines, 'plain' for human-readable.
            also_stdout: Whether to also log to stdout.
        """
        self.project_slug = project_slug
        self.log_format = log_format
        self.log_dir = str(Path(log_dir).resolve())

        # Ensure log directory exists
        os.makedirs(self.log_dir, exist_ok=True)

        # Create Python logger
        self._logger = logging.getLogger(f"masri.{project_slug}")
        self._logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
        self._logger.handlers.clear()

        # File handler
        log_file = os.path.join(self.log_dir, f"{project_slug}.log")
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(self._get_formatter())
        self._logger.addHandler(file_handler)

        # Stdout handler
        if also_stdout:
            stdout_handler = logging.StreamHandler(sys.stdout)
            stdout_handler.setFormatter(self._get_formatter())
            self._logger.addHandler(stdout_handler)

    def _get_formatter(self) -> logging.Formatter:
        """Get the appropriate log formatter."""
        if self.log_format == "json":
            return _JsonFormatter(self.project_slug)
        return logging.Formatter(
            f"%(asctime)s [{self.project_slug}] %(levelname)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

    # ------------------------------------------------------------------
    # Logging methods
    # ------------------------------------------------------------------

    def debug(self, message: str, **extra):
        self._logger.debug(message, extra={"custom": extra})

    def info(self, message: str, **extra):
        self._logger.info(message, extra={"custom": extra})

    def warning(self, message: str, **extra):
        self._logger.warning(message, extra={"custom": extra})

    def error(self, message: str, **extra):
        self._logger.error(message, extra={"custom": extra})

    def critical(self, message: str, **extra):
        self._logger.critical(message, extra={"custom": extra})

    # ------------------------------------------------------------------
    # Structured events
    # ------------------------------------------------------------------

    def log_task_start(self, task_id: str, task_type: str, **extra):
        """Log the start of a task."""
        self.info(f"Task started: {task_type}",
                  event="task_start", task_id=task_id,
                  task_type=task_type, **extra)

    def log_task_complete(self, task_id: str, task_type: str,
                          duration_seconds: float = None, **extra):
        """Log the completion of a task."""
        self.info(f"Task completed: {task_type}",
                  event="task_complete", task_id=task_id,
                  task_type=task_type,
                  duration_seconds=duration_seconds, **extra)

    def log_task_error(self, task_id: str, task_type: str,
                       error: str, **extra):
        """Log a task error."""
        self.error(f"Task failed: {task_type} — {error}",
                   event="task_error", task_id=task_id,
                   task_type=task_type, error=error, **extra)

    def log_cycle(self, cycle_number: int, projects_processed: int, **extra):
        """Log a worker cycle completion."""
        self.info(f"Cycle {cycle_number}: processed {projects_processed} projects",
                  event="cycle_complete", cycle=cycle_number,
                  projects_processed=projects_processed, **extra)


class _JsonFormatter(logging.Formatter):
    """Formats log records as JSON lines."""

    def __init__(self, project_slug: str):
        super().__init__()
        self.project_slug = project_slug

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "project": self.project_slug,
            "message": record.getMessage(),
        }

        # Add custom extra fields
        custom = getattr(record, "custom", None)
        if custom and isinstance(custom, dict):
            log_entry.update(custom)

        return json.dumps(log_entry, ensure_ascii=False)


def create_logger(config=None, global_log_dir: str = None) -> EngineLogger:
    """
    Factory function to create a logger from a ProjectConfig or env vars.

    Args:
        config: Optional ProjectConfig. If provided, uses project-specific settings.
        global_log_dir: Override for the log directory.
    """
    log_level = os.environ.get("ENGINE_LOG_LEVEL", "INFO")
    log_format = os.environ.get("ENGINE_LOG_FORMAT", "json")

    if config:
        log_dir = global_log_dir or config.resolve_path(config.paths.logs_dir)
        project_slug = config.project_slug
    else:
        log_dir = global_log_dir or os.environ.get("ENGINE_LOG_DIR", "./logs")
        project_slug = "engine"

    return EngineLogger(
        project_slug=project_slug,
        log_dir=log_dir,
        log_level=log_level,
        log_format=log_format,
    )
