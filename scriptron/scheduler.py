"""Script scheduler with execution tracking."""

import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable, List


class ExecutionResult:
    """Result of a script execution."""

    def __init__(self, return_code: int, stdout: str, stderr: str,
                 duration: float, timestamp: datetime):
        self.return_code = return_code
        self.stdout = stdout
        self.stderr = stderr
        self.duration = duration
        self.timestamp = timestamp
        self.success = return_code == 0


class ScriptScheduler:
    """Manages periodic execution of a script."""

    def __init__(self, script_path: str, script_args: List[str],
                 interval_seconds: int, work_dir: str, log_file: Optional[str] = None):
        self.script_path = script_path
        self.script_args = script_args
        self.interval_seconds = interval_seconds
        self.work_dir = work_dir
        self.log_file = log_file

        # State
        self.running = False
        self.paused = False
        self.thread: Optional[threading.Thread] = None

        # Statistics
        self.execution_count = 0
        self.success_count = 0
        self.failure_count = 0
        self.last_result: Optional[ExecutionResult] = None
        self.next_run_time: Optional[datetime] = None

        # Callbacks
        self.on_execution_start: Optional[Callable] = None
        self.on_execution_complete: Optional[Callable[[ExecutionResult], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None

        # Thread synchronization
        self._stop_event = threading.Event()
        self._run_now_event = threading.Event()
        self._lock = threading.Lock()

    def start(self):
        """Start the scheduler."""
        if self.running:
            return

        self.running = True
        self.paused = False
        self._stop_event.clear()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        self._log("Scheduler started")

    def stop(self):
        """Stop the scheduler."""
        if not self.running:
            return

        self.running = False
        self._stop_event.set()
        if self.thread:
            self.thread.join(timeout=2)
        self._log("Scheduler stopped")

    def pause(self):
        """Pause execution."""
        self.paused = True
        self._log("Scheduler paused")

    def resume(self):
        """Resume execution."""
        self.paused = False
        self._log("Scheduler resumed")

    def run_now(self):
        """Trigger immediate execution (skip waiting)."""
        self._run_now_event.set()
        self._log("Immediate execution requested")

    def _run_loop(self):
        """Main execution loop."""
        while not self._stop_event.is_set():
            # Calculate next run time
            self.next_run_time = datetime.now()

            # Wait for interval or immediate run request
            wait_time = self.interval_seconds
            start_wait = time.time()

            while wait_time > 0 and not self._stop_event.is_set():
                # Check for immediate run request
                if self._run_now_event.is_set():
                    self._run_now_event.clear()
                    break

                # Update next run time display
                self.next_run_time = datetime.fromtimestamp(
                    time.time() + wait_time
                )

                # Sleep in small increments for responsiveness
                sleep_time = min(0.1, wait_time)
                time.sleep(sleep_time)
                wait_time = self.interval_seconds - (time.time() - start_wait)

            # Check if we should stop
            if self._stop_event.is_set():
                break

            # Execute if not paused
            if not self.paused:
                self._execute()
            else:
                self._log("Skipping execution (paused)")

    def _execute(self):
        """Execute the script."""
        with self._lock:
            self.execution_count += 1

        if self.on_execution_start:
            self.on_execution_start()

        self._log(f"Executing: {self.script_path} {' '.join(self.script_args)}")

        start_time = time.time()
        timestamp = datetime.now()

        try:
            result = subprocess.run(
                [self.script_path] + self.script_args,
                cwd=self.work_dir,
                capture_output=True,
                text=True,
                timeout=None
            )

            duration = time.time() - start_time

            exec_result = ExecutionResult(
                return_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                duration=duration,
                timestamp=timestamp
            )

            with self._lock:
                self.last_result = exec_result
                if exec_result.success:
                    self.success_count += 1
                    self._log(f"✓ Execution completed successfully in {duration:.2f}s")
                    self._log_to_file(f"SUCCESS: {self.script_path} {' '.join(self.script_args)} (duration: {duration:.2f}s)")
                    if result.stdout:
                        self._log_to_file(f"STDOUT:\n{result.stdout}")
                else:
                    self.failure_count += 1
                    self._log(f"✗ Execution failed with code {result.returncode} in {duration:.2f}s")
                    self._log_to_file(f"ERROR: {self.script_path} {' '.join(self.script_args)} failed with code {result.returncode} (duration: {duration:.2f}s)")
                    if result.stderr:
                        self._log_to_file(f"STDERR:\n{result.stderr}")
                    if result.stdout:
                        self._log_to_file(f"STDOUT:\n{result.stdout}")

            if self.on_execution_complete:
                self.on_execution_complete(exec_result)

        except Exception as e:
            duration = time.time() - start_time
            exec_result = ExecutionResult(
                return_code=-1,
                stdout="",
                stderr=str(e),
                duration=duration,
                timestamp=timestamp
            )

            with self._lock:
                self.last_result = exec_result
                self.failure_count += 1

            self._log(f"✗ Execution error: {e}")
            self._log_to_file(f"EXCEPTION: {self.script_path} {' '.join(self.script_args)} - {str(e)}")

            if self.on_execution_complete:
                self.on_execution_complete(exec_result)

    def _log(self, message: str):
        """Send log message to callback."""
        if self.on_log:
            self.on_log(message)

    def _log_to_file(self, message: str):
        """Write log message to file."""
        if self.log_file:
            try:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(f"[{timestamp}] {message}\n")
            except Exception as e:
                # If we can't write to log file, just continue
                pass

    def get_stats(self):
        """Get current statistics."""
        with self._lock:
            return {
                'execution_count': self.execution_count,
                'success_count': self.success_count,
                'failure_count': self.failure_count,
                'last_result': self.last_result,
                'next_run_time': self.next_run_time,
                'running': self.running,
                'paused': self.paused,
            }
