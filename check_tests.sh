#!/bin/bash
#Comparres each test's actual output to the expected output. If they match, the test is a success. Otherwise, it is a failure.

set -u

pass=0
fail=0
failed_list=""

normalize() {
    sed 's/\r$//' "$1" | sed '$a\'
}

for expected_dir in tests/*/*/*/; do
    expected_dir=${expected_dir%/}           
    rel=${expected_dir#tests/}               
    actual_dir="actual/$rel"
    test_ok=1

    #Compares terminal output.
    if ! diff -q <(normalize "$expected_dir/output.txt") \
                 <(normalize "$actual_dir/terminal_output.txt") > /dev/null 2>&1; then
        test_ok=0
    fi

    #Compare the daily transaction file, if the test expects one.
    if [ -f "$expected_dir/daily_transaction.txt" ]; then
        if [ ! -f "$actual_dir/daily_transaction.txt" ]; then
            test_ok=0
        elif ! diff -q <(normalize "$expected_dir/daily_transaction.txt") \
                       <(normalize "$actual_dir/daily_transaction.txt") > /dev/null 2>&1; then
            test_ok=0
        fi
    fi

    if [ $test_ok -eq 1 ]; then
        echo "PASS $rel"
        pass=$((pass + 1))
    else
        echo "FAIL $rel"
        fail=$((fail + 1))
        failed_list="$failed_list $rel"
    fi
done

echo ""
echo "Passed: $pass   Failed: $fail   Total: $((pass + fail))"
if [ $fail -gt 0 ]; then
    echo "Failed tests:$failed_list"
fi
