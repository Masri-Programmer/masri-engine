"""
Masri Engine — Background Worker

Main entry point for the headless background process.
Continuously discovers and processes configured projects.

Usage:
    python3 -m workers.worker

Environment Variables:
    ENGINE_PROJECTS_DIR     — Path to the projects directory (default: ./projects)
    WORKER_POLL_INTERVAL_SECONDS — Seconds between processing cycles (default: 300)
    WORKER_MODE             — 'sequential' or 'concurrent' (default: sequential)
    WORKER_MAX_CONCURRENT   — Max concurrent project processors (default: 3)
    ENGINE_LOG_LEVEL        — Log level (default: INFO)
    ENGINE_LOG_DIR          — Global log directory (default: ./logs)
"""

import os
import signal
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config_loader import discover_projects
from core.logger import EngineLogger
from workers.project_processor import ProjectProcessor


class Worker:
    """
    Main background worker that continuously processes all configured projects.

    Designed to run under Supervisord, systemd, or any process manager.
    Handles SIGTERM/SIGINT gracefully for clean shutdown.
    """

    def __init__(self):
        self.running = False
        self.cycle_count = 0

        # Configuration from environment
        self.projects_dir = os.environ.get("ENGINE_PROJECTS_DIR", "./projects")
        self.poll_interval = int(os.environ.get("WORKER_POLL_INTERVAL_SECONDS", "300"))
        self.mode = os.environ.get("WORKER_MODE", "sequential")
        self.max_concurrent = int(os.environ.get("WORKER_MAX_CONCURRENT", "3"))

        # Engine root (parent of workers/)
        self.engine_root = str(Path(__file__).parent.parent)

        # Global logger
        log_dir = os.environ.get("ENGINE_LOG_DIR", "./logs")
        log_level = os.environ.get("ENGINE_LOG_LEVEL", "INFO")
        self.logger = EngineLogger(
            project_slug="worker",
            log_dir=log_dir,
            log_level=log_level,
            log_format=os.environ.get("ENGINE_LOG_FORMAT", "json"),
        )

    def start(self):
        """Start the worker main loop."""
        self.running = True
        self._register_signals()

        self.logger.info(
            f"Worker starting — mode={self.mode}, "
            f"interval={self.poll_interval}s, "
            f"projects_dir={self.projects_dir}"
        )

        try:
            while self.running:
                self.cycle_count += 1
                self._run_cycle()

                if self.running:
                    self.logger.debug(
                        f"Sleeping {self.poll_interval}s until next cycle"
                    )
                    # Sleep in small increments to allow graceful shutdown
                    self._interruptible_sleep(self.poll_interval)

        except KeyboardInterrupt:
            self.logger.info("Worker interrupted by user")
        finally:
            self.logger.info(
                f"Worker stopped after {self.cycle_count} cycles"
            )

    def stop(self):
        """Signal the worker to stop after the current cycle."""
        self.running = False
        self.logger.info("Shutdown signal received — finishing current cycle")

    # ------------------------------------------------------------------
    # Main cycle
    # ------------------------------------------------------------------

    def _run_cycle(self):
        """Run a single processing cycle across all projects."""
        self.logger.info(f"=== Cycle {self.cycle_count} starting ===")

        # Discover projects
        try:
            projects = discover_projects(self.projects_dir, self.engine_root)
        except Exception as e:
            self.logger.error(f"Failed to discover projects: {e}")
            return

        if not projects:
            self.logger.warning("No enabled projects found")
            return

        self.logger.info(f"Discovered {len(projects)} enabled project(s)")

        # Process projects
        results = []
        if self.mode == "concurrent" and len(projects) > 1:
            results = self._process_concurrent(projects)
        else:
            results = self._process_sequential(projects)

        # Log cycle summary
        successes = sum(1 for r in results if r.get("status") == "ok")
        errors = sum(1 for r in results if r.get("status") == "error")
        self.logger.log_cycle(
            self.cycle_count,
            len(results),
            successes=successes,
            errors=errors
        )

    def _process_sequential(self, projects: list) -> list:
        """Process projects one at a time."""
        results = []
        for config in projects:
            if not self.running:
                break
            result = self._process_project(config)
            results.append(result)
        return results

    def _process_concurrent(self, projects: list) -> list:
        """Process projects concurrently using a thread pool."""
        results = []
        max_workers = min(self.max_concurrent, len(projects))

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self._process_project, config): config
                for config in projects
            }

            for future in as_completed(futures):
                if not self.running:
                    break
                try:
                    result = future.result(timeout=300)
                    results.append(result)
                except Exception as e:
                    config = futures[future]
                    self.logger.error(
                        f"Project {config.project_slug} failed: {e}"
                    )
                    results.append({
                        "project": config.project_slug,
                        "status": "error",
                        "error": str(e),
                    })

        return results

    def _process_project(self, config) -> dict:
        """Process a single project — isolated error handling."""
        processor = ProjectProcessor(config, self.logger)
        try:
            return processor.process()
        except Exception as e:
            self.logger.error(
                f"Unhandled error processing {config.project_slug}: {e}"
            )
            return {
                "project": config.project_slug,
                "status": "error",
                "error": str(e),
            }

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def _register_signals(self):
        """Register signal handlers for graceful shutdown."""
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        sig_name = signal.Signals(signum).name
        self.logger.info(f"Received signal {sig_name}")
        self.stop()

    def _interruptible_sleep(self, seconds: int):
        """Sleep in 1-second increments, checking self.running each time."""
        for _ in range(seconds):
            if not self.running:
                break
            time.sleep(1)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    """CLI entry point."""
    # Load .env file if python-dotenv is available
    try:
        from dotenv import load_dotenv
        env_path = Path(__file__).parent.parent / ".env"
        if env_path.exists():
            load_dotenv(env_path)
    except ImportError:
        pass  # python-dotenv is optional

    worker = Worker()
    worker.start()


if __name__ == "__main__":
    main()
