#!/usr/bin/env python3
"""Command-line interface for Scriptron."""

import argparse
import sys
from pathlib import Path
from .scheduler import ScriptScheduler
from .tui import SchedulerTUI


def parse_interval(interval_str):
    """Parse interval string like '10m', '30s', '2h' to seconds."""
    if not interval_str:
        raise ValueError("Interval cannot be empty")

    unit = interval_str[-1].lower()
    try:
        value = int(interval_str[:-1])
    except ValueError:
        raise ValueError(f"Invalid interval format: {interval_str}")

    multipliers = {
        's': 1,
        'm': 60,
        'h': 3600,
        'd': 86400,
    }

    if unit not in multipliers:
        raise ValueError(f"Invalid time unit: {unit}. Use s, m, h, or d")

    return value * multipliers[unit]


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Run scripts periodically with a beautiful TUI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  scriptron script.sh --interval 10m
  scriptron script.py arg1 arg2 --interval 30s
  scriptron ~/scripts/backup.sh --interval 1h --log-file ~/logs/backup.log

Interval format:
  s - seconds (e.g., 30s)
  m - minutes (e.g., 10m)
  h - hours (e.g., 2h)
  d - days (e.g., 1d)

TUI Controls:
  Space - Pause/Resume
  R     - Run immediately
  C     - Clear logs
  Q     - Quit
        """
    )

    parser.add_argument(
        "script",
        type=str,
        help="Path to the script to run"
    )

    parser.add_argument(
        "args",
        nargs="*",
        help="Arguments to pass to the script"
    )

    parser.add_argument(
        "--interval", "-i",
        type=str,
        required=True,
        help="Interval between executions (e.g., 10m, 30s, 2h)"
    )

    parser.add_argument(
        "--work-dir", "-w",
        type=str,
        default=None,
        help="Working directory for script execution (default: script's directory)"
    )

    parser.add_argument(
        "--log-file", "-l",
        type=str,
        default="./scriptron.log",
        help="Path to log file for recording execution results and errors"
    )

    args = parser.parse_args()

    # Validate script path
    script_path = Path(args.script).expanduser().resolve()
    if not script_path.exists():
        print(f"Error: Script not found: {script_path}", file=sys.stderr)
        sys.exit(1)

    if not script_path.is_file():
        print(f"Error: Not a file: {script_path}", file=sys.stderr)
        sys.exit(1)

    # Parse interval
    try:
        interval_seconds = parse_interval(args.interval)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Determine working directory
    if args.work_dir:
        work_dir = Path(args.work_dir).expanduser().resolve()
        if not work_dir.is_dir():
            print(f"Error: Working directory not found: {work_dir}", file=sys.stderr)
            sys.exit(1)
    else:
        work_dir = script_path.parent

    # Resolve log file path if provided
    log_file = None
    if args.log_file:
        log_file = str(Path(args.log_file).expanduser().resolve())

    # Create scheduler and TUI
    scheduler = ScriptScheduler(
        script_path=str(script_path),
        script_args=args.args,
        interval_seconds=interval_seconds,
        work_dir=str(work_dir),
        log_file=log_file
    )

    tui = SchedulerTUI(scheduler)

    try:
        tui.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
