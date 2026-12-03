#!/bin/bash
# Lab 8 - Task 3: break and continue
# Print the stops of a route from start until the destination stop.
# Run from the repo root:  bash labs/lab8/p3_break_continue.sh

stops_file="dataset/processed/stops.csv"

read -r -p "Enter a route code (example A-101): " code
read -r -p "Enter your destination stop (example Farmgate): " dest
code=$(echo "$code" | tr 'a-z' 'A-Z')

found=0
while IFS=',' read -r page rcode rname order stop_en stop_bn km; do
    # continue: skip every row that is not this route
    [ "$rcode" != "$code No." ] && continue

    echo "Stop $order: $stop_en ($km km)"

    # break: stop the loop when we reach the destination
    if [ "$stop_en" = "$dest" ]; then
        found=1
        fare=$(printf "%.0f" "$(echo "$km * 2.70" | bc -l)")
        [ "$fare" -lt 10 ] && fare=10
        echo "Reached $dest after $km km. BRTA fare: Tk $fare"
        break
    fi
done < "$stops_file"

if [ "$found" -eq 0 ]; then
    echo "Destination '$dest' is not on route $code."
fi
