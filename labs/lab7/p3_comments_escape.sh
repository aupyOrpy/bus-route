#!/bin/bash
# Lab 7 - Task 3: Comments, Escape Characters and Quoting
# Run from the repo root:  bash labs/lab7/p3_comments_escape.sh

# This whole line is a comment, the shell ignores it.
route="A-101"
fare=78

# printf handles \n the same way every time
printf "Route: %s\nFull fare: Tk %s\n" "$route" "$fare"

echo 'Single quotes print literally: $route'     # prints $route
echo "Double quotes expand the value: $route"     # prints A-101
echo "Backslash escapes the dollar: Fare is \$$fare"
echo "Quote inside a string: \"Kalshi to Kanchpur Bridge\""
printf "Tab separated:\tcode\tfare\n"
