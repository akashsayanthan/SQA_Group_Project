#!/bin/bash
#Runs every test in the tests directory. Each test's "input.txt" file is fed to program's std input.
# The terminals output and daily transcation files are saved under actual/<function>/<success|failures>/<tests>/ so check_test.sh can compare them.

set -u

make --quiet || { echo "Build failed. Fix the compile errors and try again."; exit 1; }

#Fixture Files used by the tests
ACCOUNTS="current_user_accounts.txt"
GAMES="available_games.txt"
COLLECTION="game_collection.txt"

#Clears results from previous test runs
rm -rf actual

count = 0
for input in tests/*/*/*/input.txt; do
    test_dir=$(dirname "$input")              
    rel=${test_dir#tests/}                    
    out_dir="actual/$rel"
    mkdir -p "$out_dir"

    #uses tests own game
    games_file="$GAMES"
    if [ -f "$test_dir/available_games.txt" ]; then
        games_file="$test_dir/available_games.txt"
    fi

    echo "running test $rel"

    #Daily transaction is written at logout and saved to 
    ./distribution "$ACCOUNTS" "$games_file" "$COLLECTION" "$out_dir/daily_transaction.txt" \
        < "$input" > "$out_dir/terminal_output.txt"

    count=$((count + 1))
done

echo "Ran $count tests. Results are in the actual/ folder."