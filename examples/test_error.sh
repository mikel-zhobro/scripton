#!/usr/bin/env bash
# Script that randomly succeeds or fails for testing error logging

RANDOM_NUM=$((RANDOM % 3))

if [ $RANDOM_NUM -eq 0 ]; then
    echo "Error: Something went wrong!" >&2
    echo "This is stdout output before failure"
    exit 1
elif [ $RANDOM_NUM -eq 1 ]; then
    echo "Success: Everything is fine"
    exit 0
else
    echo "Warning: Partial success"
    echo "Minor issue detected" >&2
    exit 0
fi
