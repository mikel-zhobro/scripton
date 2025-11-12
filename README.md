# Scriptron 🚀

A simple, powerful CLI tool to run any script periodically with a beautiful TUI (Terminal User Interface).

## Features

- ⏰ Schedule any script to run at custom intervals
- 📺 Real-time TUI with live logs and status
- ⚡ Start, stop, pause/resume execution
- 📊 Track execution count, success/failure rates
- 💾 View last execution output
- 📝 Log errors and execution results to file
- 🎨 Beautiful terminal interface using Rich

## Installation

```bash
cd scriptron
pip install -e .
```

## Usage

```bash
# Basic usage - run a script every 10 minutes
scriptron /path/to/script.sh --interval 10m

# Pass arguments to your script
scriptron /path/to/script.sh arg1 arg2 arg3 --interval 30s

# Named arguments work too
scriptron script.py --input data.csv --output results.json --interval 5m

# Different interval formats
scriptron script.py --interval 5s    # 5 seconds
scriptron script.py --interval 10m   # 10 minutes
scriptron script.py --interval 2h    # 2 hours
scriptron script.py --interval 1d    # 1 day

# Enable logging to file
scriptron script.sh --interval 10m --log-file /path/to/logfile.log
```

### Error and Execution Logging

Scriptron can log all execution results, errors, and output to a file:

```bash
# Log to a specific file
scriptron myscript.sh --interval 10m --log-file ~/logs/myscript.log

# Logs include:
# - Timestamp of each execution
# - Success/failure status
# - Exit codes for failures
# - stdout and stderr output
# - Exception details if any
```

The log file will contain timestamped entries like:
```
[2025-11-12 14:30:00] SUCCESS: /path/to/script.sh (duration: 1.23s)
[2025-11-12 14:30:00] STDOUT:
Script output here...
[2025-11-12 14:40:00] ERROR: /path/to/script.sh failed with code 1 (duration: 0.45s)
[2025-11-12 14:40:00] STDERR:
Error message here...
```

### Passing Arguments to Scripts

Scriptron supports passing any arguments to your scripts. Simply place them between the script path and the `--interval` flag:

```bash
# Pass positional arguments
scriptron myscript.sh arg1 arg2 --interval 10m

# Pass flags and options to your script
scriptron backup.py --source /data --dest /backup --interval 1h

# Mix of both
scriptron process.sh input.txt --verbose --format json --interval 30s
```

**Important:** Arguments before `--interval` are passed to your script, while `--interval` and other flags after it control Scriptron itself.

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

### Test Script Arguments

Try the included example script that demonstrates argument handling:

```bash
# Pass arguments to the script
scriptron examples/echo_args.sh hello world "test arg" --interval 5s
```

This will show you how arguments are passed to your script in each execution.

### Using the TUI

When you run scriptron, it opens a beautiful TUI where you can:
- See the script execute at your specified interval
- Watch live logs with timestamps
- Pause/resume with **Space**
- Trigger immediate run with **R**
- Clear logs with **C**
- Quit with **Q**

### Real-World Examples

```bash
# Sync wandb results every 10 minutes with logging
scriptron ~/scripts/ssh_wandb_sync_mn5.sh /remote/path /local/dest --interval 10m --log-file ~/logs/wandb_sync.log

# Daily backup with error logging
scriptron /usr/local/bin/backup.sh --interval 1d --log-file ~/logs/backup.log

# Monitor with arguments and logging
scriptron ./monitor.py --host localhost --port 8080 --interval 5m --log-file ~/logs/monitor.log

# Process files with flags (log errors for debugging)
scriptron ./process.sh input.txt --verbose --format json --interval 30s --log-file ~/logs/process.log
```
