#!/bin/bash
# Lab 7 - Task 4: Reading User Input
# Ask the user for a route code and show that route from routes.csv
# Run from the repo root:  bash labs/lab7/p4_read_input.sh

routes_file="dataset/processed/routes.csv"

read -r -p "Enter your name: " name
printf "Hello, %s! Welcome to the Dhaka Bus Route Finder.\n" "$name"

read -r -p "Enter a route code (example A-101): " code
code=$(echo "$code" | tr 'a-z' 'A-Z')   # make it uppercase

# route codes in the CSV look like "A-101 No."
line=$(grep "^$code No\.," "$routes_file")

if [[ -z "$line" ]]; then
    echo "Sorry, route $code was not found."
    exit 1
fi

# split the CSV line into variables (IFS = field separator)
IFS=',' read -r rcode rname nstops length start end gap fare <<< "$line"

echo "Route code  : $rcode"
echo "Route name  : $rname"
echo "From -> To  : $start -> $end"
echo "Stops       : $nstops"
echo "Length (km) : $length"
echo "Full fare   : Tk $fare"
