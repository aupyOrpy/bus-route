#!/bin/bash
# Lab 7 - Task 5: Operators (arithmetic, comparison, logical)
# Compare two routes from our dataset.
# Run from the repo root:  bash labs/lab7/p5_operators.sh

routes_file="dataset/processed/routes.csv"

read -r -p "Enter first route code  (example A-101): " c1
read -r -p "Enter second route code (example A-102): " c2
c1=$(echo "$c1" | tr 'a-z' 'A-Z')
c2=$(echo "$c2" | tr 'a-z' 'A-Z')

# column 3 = num_stops, column 8 = full_fare_tk
a=$(grep "^$c1 No\.," "$routes_file" | cut -d, -f3)
b=$(grep "^$c2 No\.," "$routes_file" | cut -d, -f3)
fa=$(grep "^$c1 No\.," "$routes_file" | cut -d, -f8)
fb=$(grep "^$c2 No\.," "$routes_file" | cut -d, -f8)

if [[ -z "$a" || -z "$b" ]]; then
    echo "One of the route codes was not found."
    exit 1
fi

echo "--- Arithmetic operators (stops) ---"
echo "$c1 stops = $a, $c2 stops = $b"
echo "Sum        : $((a + b))"
echo "Difference : $((a - b))"
echo "Product    : $((a * b))"
echo "Division   : $((a / b))   (integer only!)"
echo "Remainder  : $((a % b))"
echo "Fare total for both trips: Tk $((fa + fb))"

echo "--- Comparison operators ---"
if (( a > b )); then
    echo "$c1 has more stops than $c2"
elif (( a == b )); then
    echo "$c1 and $c2 have the same number of stops"
else
    echo "$c2 has more stops than $c1"
fi

if [[ "$c1" == "$c2" ]]; then
    echo "You entered the same route twice."
fi

echo "--- Logical operators ---"
# a "medium" route has 10 to 20 stops
if [[ "$a" -ge 10 && "$a" -le 20 ]]; then
    echo "$c1 is a medium route (10-20 stops)"
else
    echo "$c1 is not a medium route"
fi
if [[ "$fa" -gt 100 || "$fb" -gt 100 ]]; then
    echo "At least one of the routes costs more than Tk 100"
fi
