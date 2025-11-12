"""Terminal User Interface for Scriptron."""

import sys
import time
from datetime import datetime
from collections import deque
from typing import Optional

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.live import Live
from rich import box

from .scheduler import ScriptScheduler, ExecutionResult


class SchedulerTUI:
    """TUI for monitoring and controlling the scheduler."""

    def __init__(self, scheduler: ScriptScheduler, max_logs: int = 100):
        self.scheduler = scheduler
        self.console = Console()
        self.logs = deque(maxlen=max_logs)
        self.last_result: Optional[ExecutionResult] = None

        # Set up callbacks
        self.scheduler.on_execution_start = self._on_execution_start
        self.scheduler.on_execution_complete = self._on_execution_complete
        self.scheduler.on_log = self._on_log

    def _on_execution_start(self):
        """Called when execution starts."""
        self._add_log("🚀 Starting execution...")

    def _on_execution_complete(self, result: ExecutionResult):
        """Called when execution completes."""
        self.last_result = result

    def _on_log(self, message: str):
        """Called when a log message is generated."""
        self._add_log(message)

    def _add_log(self, message: str):
        """Add a log message with timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[dim]{timestamp}[/dim] {message}")

    def _create_header(self) -> Panel:
        """Create header panel."""
        text = Text()
        text.append("Scriptron ", style="bold cyan")
        text.append("⚡ Script Scheduler", style="bold white")
        return Panel(text, box=box.DOUBLE, style="cyan")

    def _create_status_panel(self) -> Panel:
        """Create status panel."""
        stats = self.scheduler.get_stats()

        table = Table.grid(padding=(0, 2))
        table.add_column(style="bold")
        table.add_column()

        # Script info
        table.add_row("Script:", self.scheduler.script_path)
        if self.scheduler.script_args:
            table.add_row("Arguments:", " ".join(self.scheduler.script_args))
        table.add_row("Working Dir:", self.scheduler.work_dir)
        table.add_row("Interval:", f"{self.scheduler.interval_seconds}s")

        # Status
        if stats['running']:
            if stats['paused']:
                status = "[yellow]⏸ PAUSED[/yellow]"
            else:
                status = "[green]▶ RUNNING[/green]"
        else:
            status = "[red]⏹ STOPPED[/red]"
        table.add_row("Status:", status)

        # Next run
        if stats['next_run_time'] and stats['running'] and not stats['paused']:
            time_until = (stats['next_run_time'] - datetime.now()).total_seconds()
            if time_until > 0:
                table.add_row("Next Run:", f"in {int(time_until)}s")
            else:
                table.add_row("Next Run:", "now")

        return Panel(table, title="[bold]Status", border_style="green")

    def _create_stats_panel(self) -> Panel:
        """Create statistics panel."""
        stats = self.scheduler.get_stats()

        table = Table.grid(padding=(0, 2))
        table.add_column(style="bold")
        table.add_column()

        table.add_row("Total Runs:", str(stats['execution_count']))
        table.add_row("Successful:", f"[green]{stats['success_count']}[/green]")
        table.add_row("Failed:", f"[red]{stats['failure_count']}[/red]")

        if stats['execution_count'] > 0:
            success_rate = (stats['success_count'] / stats['execution_count']) * 100
            table.add_row("Success Rate:", f"{success_rate:.1f}%")

        return Panel(table, title="[bold]Statistics", border_style="blue")

    def _create_last_execution_panel(self) -> Panel:
        """Create last execution result panel."""
        if not self.last_result:
            return Panel(
                "[dim]No executions yet[/dim]",
                title="[bold]Last Execution",
                border_style="yellow"
            )

        result = self.last_result

        # Create output display
        lines = []
        lines.append(f"[bold]Time:[/bold] {result.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"[bold]Duration:[/bold] {result.duration:.2f}s")

        if result.success:
            lines.append(f"[bold]Status:[/bold] [green]✓ Success[/green]")
        else:
            lines.append(f"[bold]Status:[/bold] [red]✗ Failed (code {result.return_code})[/red]")

        lines.append("")

        # Show output (truncated)
        if result.stdout:
            lines.append("[bold]Output:[/bold]")
            output_lines = result.stdout.strip().split('\n')[-10:]  # Last 10 lines
            for line in output_lines:
                lines.append(f"  {line}")

        if result.stderr:
            lines.append("[bold]Errors:[/bold]")
            error_lines = result.stderr.strip().split('\n')[-10:]  # Last 10 lines
            for line in error_lines:
                lines.append(f"  [red]{line}[/red]")

        content = "\n".join(lines)
        border_style = "green" if result.success else "red"

        return Panel(content, title="[bold]Last Execution", border_style=border_style)

    def _create_logs_panel(self) -> Panel:
        """Create logs panel."""
        if not self.logs:
            content = "[dim]No logs yet[/dim]"
        else:
            # Show last 15 logs
            content = "\n".join(list(self.logs)[-15:])

        return Panel(
            content,
            title="[bold]Logs",
            border_style="magenta"
        )

    def _create_controls_panel(self) -> Panel:
        """Create controls panel."""
        table = Table.grid(padding=(0, 2))
        table.add_column(style="bold cyan")
        table.add_column()

        table.add_row("Space", "Pause/Resume")
        table.add_row("R", "Run immediately")
        table.add_row("C", "Clear logs")
        table.add_row("Q", "Quit")

        return Panel(table, title="[bold]Controls", border_style="cyan")

    def _create_layout(self) -> Layout:
        """Create the main layout."""
        layout = Layout()

        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="controls", size=8),
        )

        layout["main"].split_row(
            Layout(name="left"),
            Layout(name="right"),
        )

        layout["left"].split_column(
            Layout(name="status"),
            Layout(name="logs"),
        )

        layout["right"].split_column(
            Layout(name="stats", size=10),
            Layout(name="last_execution"),
        )

        return layout

    def _update_layout(self, layout: Layout):
        """Update the layout with current data."""
        layout["header"].update(self._create_header())
        layout["status"].update(self._create_status_panel())
        layout["stats"].update(self._create_stats_panel())
        layout["last_execution"].update(self._create_last_execution_panel())
        layout["logs"].update(self._create_logs_panel())
        layout["controls"].update(self._create_controls_panel())

    def run(self):
        """Run the TUI."""
        import sys
        import tty
        import termios
        import select

        # Start the scheduler
        self.scheduler.start()
        self._add_log("TUI started. Press 'Q' to quit.")

        # Create layout
        layout = self._create_layout()

        # Save terminal settings
        if sys.stdin.isatty():
            old_settings = termios.tcgetattr(sys.stdin)

        try:
            # Set terminal to raw mode for key capture
            if sys.stdin.isatty():
                tty.setcbreak(sys.stdin.fileno())

            with Live(layout, refresh_per_second=4, screen=True):
                while True:
                    # Update display
                    self._update_layout(layout)

                    # Check for key press (non-blocking)
                    if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0.1)[0]:
                        key = sys.stdin.read(1).lower()

                        if key == 'q':
                            break
                        elif key == ' ':
                            if self.scheduler.paused:
                                self.scheduler.resume()
                            else:
                                self.scheduler.pause()
                        elif key == 'r':
                            self.scheduler.run_now()
                        elif key == 'c':
                            self.logs.clear()
                            self._add_log("Logs cleared")
                    else:
                        time.sleep(0.1)

        finally:
            # Restore terminal settings
            if sys.stdin.isatty():
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

            # Stop scheduler
            self.scheduler.stop()

            self.console.print("\n[bold green]Scriptron stopped. Goodbye![/bold green]")
