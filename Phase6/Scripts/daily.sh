#!/usr/bin/env bash
# Daily script: runs the Front End once for each transaction session, merges the
# daily transaction files, then runs the Back End on the merged file.
#
# Usage: daily.sh <sessions folder> <old users> <old games> <old collection> <output folder>
#   sessions folder : one .inp file per session (typed commands, read as the Front End's input)
#   old files       : the current user accounts, available games and game collection files
#   output folder   : receives daily/ (one transaction file per session, merged.atf, session logs)
#                     and the new users, new games and new collection files
#
# Set INTERACTIVE=1 to type the sessions at the keyboard instead of reading the .inp files.
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FRONT_END="$ROOT/FrontEnd/frontend"
BACK_END="$ROOT/BackEnd/backend.py"

if [ "$#" -ne 5 ]; then
    echo "Usage: $0 <sessions folder> <old users> <old games> <old collection> <output folder>" >&2
    exit 1
fi
SESSIONS="$1"; OLD_USERS="$2"; OLD_GAMES="$3"; OLD_COLLECTION="$4"; OUT="$5"

# Full paths, because the Front End is started from inside the output folder
OLD_USERS="$(cd "$(dirname "$OLD_USERS")" && pwd)/$(basename "$OLD_USERS")"
OLD_GAMES="$(cd "$(dirname "$OLD_GAMES")" && pwd)/$(basename "$OLD_GAMES")"
OLD_COLLECTION="$(cd "$(dirname "$OLD_COLLECTION")" && pwd)/$(basename "$OLD_COLLECTION")"

mkdir -p "$OUT/daily"
rm -f "$OUT/daily"/*

# Step 1: one Front End run per session, each writing its own daily transaction file
session_count=0
for session in "$SESSIONS"/*.inp; do
    session_count=$((session_count + 1))
    number=$(printf "%02d" "$session_count")
    daily_file="$OUT/daily/transaction_$number.atf"
    : > "$daily_file"   # the Front End appends to this file, so it starts empty
    if [ "${INTERACTIVE:-0}" = "1" ]; then
        echo "Session $number: type the commands for session $number, then end input (Ctrl+D)."
        "$FRONT_END" "$OLD_USERS" "$OLD_GAMES" "$OLD_COLLECTION" "$daily_file"
    else
        "$FRONT_END" "$OLD_USERS" "$OLD_GAMES" "$OLD_COLLECTION" "$daily_file" \
            < "$session" > "$OUT/daily/session_$number.log"
    fi
done

# Step 2: concatenate the daily transaction files into the merged file
cat "$OUT"/daily/transaction_*.atf > "$OUT/daily/merged.atf"

# Step 3: run the Back End on the merged file, writing the new master files
python3 "$BACK_END" "$OLD_USERS" "$OLD_GAMES" "$OLD_COLLECTION" "$OUT/daily/merged.atf" \
    "$OUT/new_users.txt" "$OUT/new_games.txt" "$OUT/new_collection.txt" | tee "$OUT/backend_summary.txt"

echo "Daily run complete: $session_count session(s). Output in $OUT"
