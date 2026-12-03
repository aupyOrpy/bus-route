#!/bin/bash
# Lab 8 - Task 7: Lecture exercises solved on our project dataset
# Run from the repo root:  bash labs/lab8/p7_exercises.sh

routes_file="dataset/processed/routes.csv"

# Exercise: largest of three numbers (if-elif-else)
# -> which of three routes is the longest?
echo "== Longest of three routes =="
read -r -p "First route code: "  r1
read -r -p "Second route code: " r2
read -r -p "Third route code: "  r3
get_km() { grep "^$(echo "$1" | tr 'a-z' 'A-Z') No\.," "$routes_file" | cut -d, -f4; }
a=$(get_km "$r1"); b=$(get_km "$r2"); c=$(get_km "$r3")
if [[ -z "$a" || -z "$b" || -z "$c" ]]; then
    echo "One of the routes was not found."
    exit 1
fi
# lengths have decimals, so compare with bc (1 = true)
if [ "$(echo "$a >= $b && $a >= $c" | bc)" -eq 1 ]; then
    echo "Longest: $r1 ($a km)"
elif [ "$(echo "$b >= $a && $b >= $c" | bc)" -eq 1 ]; then
    echo "Longest: $r2 ($b km)"
else
    echo "Longest: $r3 ($c km)"
fi

# Exercise: store six integers in an array and find the largest
# -> fares of the first six routes
echo
echo "== Largest fare among the first six routes (array) =="
fares=( $(tail -n +2 "$routes_file" | head -6 | cut -d, -f8) )
codes=( $(tail -n +2 "$routes_file" | head -6 | cut -d, -f1 | cut -d' ' -f1) )
max=${fares[0]}
max_code=${codes[0]}
for ((i=0; i<${#fares[@]}; i++)); do
    if (( fares[i] > max )); then
        max=${fares[i]}
        max_code=${codes[i]}
    fi
done
echo "Array elements: ${fares[@]}"
echo "The largest fare is: Tk $max ($max_code)"

# Exercise: numbers 1..N divisible by 3, and count them
# -> list the first N routes whose number of stops is divisible by 3
echo
echo "== Routes (among first N) whose stop count is divisible by 3 =="
read -r -p "Enter N: " N
if ! [[ $N =~ ^[0-9]+$ ]]; then
    echo "Error: please enter a non-negative integer."
    exit 1
fi
count=0
i=0
while IFS=',' read -r code name stops rest; do
    ((i++))
    [ $i -gt "$N" ] && break
    if (( stops % 3 == 0 )); then
        echo "$code - $stops stops"
        ((count++))
    fi
done < <(tail -n +2 "$routes_file")
echo "Total: $count"

# Exercise: divisible by both 3 and 5 / only one / none
# -> check a route's full fare
echo
echo "== Is the fare divisible by 3 and 5? =="
read -r -p "Route code: " rc
fare=$(grep "^$(echo "$rc" | tr 'a-z' 'A-Z') No\.," "$routes_file" | cut -d, -f8)
if [ -z "$fare" ]; then
    echo "Route not found"
elif (( fare % 3 == 0 && fare % 5 == 0 )); then
    echo "Fare Tk $fare is divisible by both 3 and 5."
elif (( fare % 3 == 0 )); then
    echo "Fare Tk $fare is divisible by 3 only."
elif (( fare % 5 == 0 )); then
    echo "Fare Tk $fare is divisible by 5 only."
else
    echo "Fare Tk $fare is divisible by neither 3 nor 5."
fi

# Exercise: factorial -> number of ways to visit k stops in a different order
echo
echo "== Factorial: in how many orders can you visit k stops? =="
read -r -p "Enter k: " n
if ! [[ $n =~ ^[0-9]+$ ]]; then
    echo "Error: please enter a non-negative integer."
    exit 1
fi
fact=1
for ((i=2; i<=n; i++)); do
    fact=$((fact * i))
done
echo "Factorial of $n is $fact"
