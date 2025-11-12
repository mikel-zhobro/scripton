# Scriptron 🚀

A simple, powerful CLI tool to run any script periodically with a beautiful TUI (Terminal User Interface).

## Features

- ⏰ Schedule any script to run at custom intervals
- 📺 Real-time TUI with live logs and status
- ⚡ Start, stop, pause/resume execution
- 📊 Track execution count, success/failure rates
- 💾 View last execution output
- 🎨 Beautiful terminal interface using Rich

## Installation

```bash
cd scriptron
pip install -e .
```

## Usage

```bash
# Run a script every 10 minutes
scriptron /path/to/script.sh --interval 10m

# With arguments
scriptron /path/to/script.sh arg1 arg2 --interval 30s

# Different interval formats
scriptron script.py --interval 5s    # 5 seconds
scriptron script.py --interval 10m   # 10 minutes
scriptron script.py --interval 2h    # 2 hours
```

## TUI Controls

- **Space**: Pause/Resume execution
- **R**: Run immediately (skip waiting)
- **C**: Clear logs
- **Q**: Quit

## Examples

### Quick Test with Echo Time Script

Try the included example script that prints the current time:

```bash
# Run every 10 seconds
scriptron examples/echo_time.sh --interval 10s

# Run every 30 seconds
scriptron examples/echo_time.sh --interval 30s
```

This will open a beautiful TUI where you can:
- See the script execute every 10 seconds
- Watch live logs with timestamps
- Pause/resume with **Space**
- Trigger immediate run with **R**
- Quit with **Q**

### Real-World Example

```bash
# Sync wandb results every 10 minutes
scriptron ~/scripts/ssh_wandb_sync_mn5.sh /remote/path /local/dest --interval 10m

# Daily backup
scriptron /usr/local/bin/backup.sh --interval 1d

# Monitor with arguments
scriptron ./monitor.py --host localhost --port 8080 --interval 5m
```
