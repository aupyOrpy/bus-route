#!/bin/bash
# Lab 7 - Task 6: Floating Point Calculation with bc
# BRTA fare calculator + overcharge check (core idea of our project)
# Run from the repo root:  bash labs/lab7/p6_fare_calculator.sh

readonly FARE_PER_KM=2.70
readonly MIN_FARE=10

read -r -p "Enter travel distance in km: " km
read -r -p "How much did the conductor take (Tk)? " paid

# validate input: number with optional decimal part
if ! [[ "$km" =~ ^[0-9]+([.][0-9]+)?$ && "$paid" =~ ^[0-9]+([.][0-9]+)?$ ]]; then
    echo "Error: please enter numbers only."
    exit 1
fi

fare=$(echo "scale=2; $km * $FARE_PER_KM" | bc -l)

# minimum fare rule: bc prints 1 if the comparison is true
if [ "$(echo "$fare < $MIN_FARE" | bc -l)" -eq 1 ]; then
    fare=$MIN_FARE
fi
fare_round=$(printf "%.0f" "$fare")      # BRTA rounds to whole taka

extra=$(echo "scale=2; $paid - $fare_round" | bc -l)

printf "Distance       : %s km\n" "$km"
printf "Exact fare     : Tk %s\n" "$fare"
printf "BRTA fare      : Tk %s\n" "$fare_round"
printf "You paid       : Tk %s\n" "$paid"

if [ "$(echo "$extra > 0" | bc -l)" -eq 1 ]; then
    percent=$(echo "scale=2; $extra * 100 / $fare_round" | bc -l)
    printf "Overcharged by : Tk %s (%s%%)\n" "$extra" "$percent"
else
    echo "Fare is OK, you were not overcharged."
fi
