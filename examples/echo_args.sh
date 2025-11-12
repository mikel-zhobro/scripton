#!/usr/bin/env bash
# Script that demonstrates argument handling
# Usage: echo_args.sh arg1 arg2 arg3

echo "Script called with $# arguments"
echo "Arguments:"
for i in "$@"; do
    echo "  - $i"
done
echo "---"
echo "Current time: $(date '+%Y-%m-%d %H:%M:%S')"
