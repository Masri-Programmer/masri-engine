"""
Masri Engine — Scheduler Utilities

Provides scheduling helpers for the background worker,
including interval management and optional cron-like scheduling.
"""

import time
from datetime import datetime, timezone
from typing import Optional, Callable


class IntervalScheduler:
    """
    Simple interval-based scheduler for the worker loop.

    Tracks when each project was last processed and determines
    whether it's due for another cycle.
    """

    def __init__(self, default_interval: int = 300):
        """
        Args:
            default_interval: Default interval in seconds between processing runs.
        """
        self.default_interval = default_interval
        self._last_run: dict[str, float] = {}

    def is_due(self, project_slug: str, interval: int = None) -> bool:
        """
        Check if a project is due for processing.

        Args:
            project_slug: The project identifier.
            interval: Override interval for this project (seconds).

        Returns:
            True if the project should be processed.
        """
        effective_interval = interval or self.default_interval
        last = self._last_run.get(project_slug, 0)
        return (time.time() - last) >= effective_interval

    def mark_completed(self, project_slug: str):
        """Mark a project as just completed."""
        self._last_run[project_slug] = time.time()

    def get_next_run_in(self, project_slug: str,
                        interval: int = None) -> float:
        """
        Get the number of seconds until the next scheduled run.

        Returns:
            Seconds until next run, or 0 if already due.
        """
        effective_interval = interval or self.default_interval
        last = self._last_run.get(project_slug, 0)
        remaining = effective_interval - (time.time() - last)
        return max(0, remaining)

    def get_status(self) -> dict:
        """Get scheduling status for all tracked projects."""
        now = time.time()
        status = {}
        for slug, last_run in self._last_run.items():
            elapsed = now - last_run
            status[slug] = {
                "last_run": datetime.fromtimestamp(
                    last_run, tz=timezone.utc
                ).isoformat(),
                "elapsed_seconds": round(elapsed, 1),
                "next_in_seconds": round(
                    max(0, self.default_interval - elapsed), 1
                ),
            }
        return status


class HealthCheck:
    """
    Optional HTTP health check endpoint for process monitors.

    Runs a minimal HTTP server on a configurable port that responds
    with 200 OK and basic status information.
    """

    def __init__(self, port: int, worker_status_fn: Callable = None):
        """
        Args:
            port: Port to listen on. Set to 0 to disable.
            worker_status_fn: Callable that returns a status dict.
        """
        self.port = port
        self.worker_status_fn = worker_status_fn
        self._server = None

    def start(self):
        """Start the health check server in a background thread."""
        if self.port <= 0:
            return

        import threading
        from http.server import HTTPServer, BaseHTTPRequestHandler
        import json

        status_fn = self.worker_status_fn

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                status = status_fn() if status_fn else {"status": "ok"}
                self.wfile.write(json.dumps(status).encode())

            def log_message(self, format, *args):
                pass  # Suppress default logging

        self._server = HTTPServer(("0.0.0.0", self.port), Handler)
        thread = threading.Thread(target=self._server.serve_forever,
                                  daemon=True)
        thread.start()

    def stop(self):
        """Stop the health check server."""
        if self._server:
            self._server.shutdown()
