#!/usr/bin/env bash
# Weekly script: runs the Daily script five times, simulating five days of operation.
# Each day uses its own sessions folder (Sessions/dayN). Day 1 starts from the
# original master files in FrontEnd/data; every later day starts from the new
# master files the previous day's Back End wrote.
#
# Usage: weekly.sh [output folder]   (default: Runs/ next to this folder)
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNS="${1:-$ROOT/Runs}"

users="$ROOT/FrontEnd/data/users.txt"
games="$ROOT/FrontEnd/data/games.txt"
collection="$ROOT/FrontEnd/data/collection.txt"

for day in 1 2 3 4 5; do
    out="$RUNS/day$day"
    echo "=== Day $day ==="
    "$ROOT/Scripts/daily.sh" "$ROOT/Sessions/day$day" "$users" "$games" "$collection" "$out"
    users="$out/new_users.txt"
    games="$out/new_games.txt"
    collection="$out/new_collection.txt"
done

echo "Weekly run complete. Day 5 master files: $RUNS/day5"
