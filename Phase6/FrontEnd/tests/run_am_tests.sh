#!/usr/bin/env bash
# Automated checks of the Account Manager (AM) rules in the Front End.
# Each check runs the Front End on typed commands and looks for an expected message.
# Usage (from the FrontEnd folder, after make): tests/run_am_tests.sh
set -u

FRONT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
FRONT_END="$FRONT_DIR/frontend"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# Starting accounts: one of each type, including an AM account
cat > "$WORK/users_start.txt" << 'USERS'
admin           AA 001000.00
manager         AM 000100.00
fulluser        FS 000500.00
seller          SS 000500.00
END                000000.00
USERS

passed=0
failed=0

# Runs one check: name, commands (typed in order), and a text the output must contain.
check() {
    local name="$1" commands="$2" expected="$3"
    local dir="$WORK/case_$passed$failed"
    mkdir -p "$dir"
    cp "$WORK/users_start.txt" "$dir/users.txt"
    cp "$FRONT_DIR/data/games.txt" "$dir/games.txt"
    cp "$FRONT_DIR/data/collection.txt" "$dir/collection.txt"
    local output
    output="$(printf "%b" "$commands" | "$FRONT_END" "$dir/users.txt" "$dir/games.txt" \
        "$dir/collection.txt" "$dir/day.atf" 2>&1)"
    if printf "%s" "$output" | grep -qF -- "$expected"; then
        passed=$((passed + 1))
        echo "PASS  $name"
    else
        failed=$((failed + 1))
        echo "FAIL  $name  (expected: $expected)"
        printf "%s\n" "$output" | sed 's/^/      | /'
    fi
}

# An AM can log in like any other account
check "AM logs in" "login\nmanager\nlogout\n" "Welcome manager (AM)."

# An AM cannot buy or sell
check "AM cannot buy" "login\nmanager\nbuy\n" "permission denied."
check "AM cannot sell" "login\nmanager\nsell\n" "permission denied."

# An AM cannot create or delete admins
check "AM cannot create an admin" "login\nmanager\ncreate\nnewaa\nAA\n" "permission denied."
check "AM cannot delete an admin" "login\nmanager\ndelete\nadmin\n" "permission denied."

# An AM can create and delete ordinary accounts
check "AM creates a full standard account" "login\nmanager\ncreate\nnewfs\nFS\n" "User newfs created."
check "AM deletes a full standard account" "login\nmanager\ndelete\nfulluser\n" "User fulluser deleted."

# An AM has admin privileges for the other transactions
check "AM adds credit to an admin account" "login\nmanager\naddcredit\n5.00\nadmin\n" "Added 5.00 credit to admin."
check "AM refunds between accounts" "login\nmanager\nrefund\nfulluser\nseller\n1.00\n" "Refund of 1.00 from seller to fulluser complete."
check "AM lists accounts" "login\nmanager\nlistaccounts\n" "admin - AA"
check "AM searches" "login\nmanager\nsearch\nadmin\n" "admin"

# Admin rules still hold for ordinary admins
check "admin creates an admin" "login\nadmin\ncreate\nnewaa\nAA\n" "User newaa created."

echo ""
echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
