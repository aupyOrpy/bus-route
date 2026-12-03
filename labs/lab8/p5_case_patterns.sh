#!/bin/bash
# Lab 8 - Task 5: case with patterns
# 1) Tell the route series from the code (A-1xx, A-2xx ...)
# 2) Turn a passenger rating (1-5) into a word
# Run from the repo root:  bash labs/lab8/p5_case_patterns.sh

read -r -p "Enter a route code (example A-101): " code
code=$(echo "$code" | tr 'a-z' 'A-Z')

case $code in
    A-1[0-9][0-9]) echo "$code: Series A-100" ;;
    A-2[0-9][0-9]) echo "$code: Series A-200" ;;
    A-3[0-9][0-9]) echo "$code: Series A-300" ;;
    A-4[0-9][0-9]) echo "$code: Series A-400" ;;
    A-*)           echo "$code: Other A series route" ;;
    *)             echo "$code: Not a valid BRTA route code" ;;
esac

read -r -p "Rate the fare of your last trip (1-5): " rating
case $rating in
    1|2) echo "Bad - you may have been overcharged." ;;
    3)   echo "Average." ;;
    4|5) echo "Good - fair price." ;;
    *)   echo "Invalid rating." ;;
esac

# character patterns: what does the stop name start with?
read -r -p "Enter a stop name (e.g. Farmgate, mirpur-10, 3 Rasta): " stop
first=${stop:0:1}        # first character
case $first in
    [a-z]) echo "'$stop' starts with a lowercase letter" ;;
    [A-Z]) echo "'$stop' starts with an uppercase letter" ;;
    [0-9]) echo "'$stop' starts with a digit" ;;
    *)     echo "'$stop' starts with some other character" ;;
esac
