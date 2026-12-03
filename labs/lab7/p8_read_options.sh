#!/bin/bash
# Lab 7 - Task 8: More ways to read input (read -p, -s, -t, -a)
# Run from the repo root:  bash labs/lab7/p8_read_options.sh

routes_file="dataset/processed/routes.csv"
feedback_file="dataset/app_data/feedback.json"

# 1) plain read on the next line
echo "Enter your name:"
read -r name
echo "Hello, $name"

# 2) read -a : read many route codes into an array
read -r -p "Enter some route codes separated by space (e.g. A-101 A-102): " -a codes
echo "You entered ${#codes[@]} routes."
for c in "${codes[@]}"; do
    c=$(echo "$c" | tr 'a-z' 'A-Z')
    fare=$(grep "^$c No\.," "$routes_file" | cut -d, -f8)
    if [ -n "$fare" ]; then
        echo "  $c -> full fare Tk $fare"
    else
        echo "  $c -> not found"
    fi
done

# 3) read -t : quiz with a 10 second time limit
read -r -t 10 -p "Quick! Minimum bus fare in Dhaka (Tk)? " ans
if [ -z "$ans" ]; then
    echo
    echo "Time is up! The answer is Tk 10."
elif [ "$ans" = "10" ]; then
    echo "Correct!"
else
    echo "Wrong, the answer is Tk 10."
fi

# 4) read -s : silent input (password is not shown on screen)
read -r -s -p "Admin password to see feedback count: " pass
echo
if [ "$pass" = "admin123" ]; then
    total=$(grep -c '"route_code"' "$feedback_file")
    echo "Access granted. Total passenger feedback: $total"
else
    echo "Wrong password."
fi
